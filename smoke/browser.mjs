import { spawn } from 'node:child_process';
import { access, mkdtemp, readFile, rm } from 'node:fs/promises';
import { join, resolve, dirname, basename } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';

async function findBrowser(explicit) {
  const candidates = explicit ? [explicit] : [
    ...['ProgramFiles(x86)', 'ProgramFiles'].flatMap(key => process.env[key] ? [
      join(process.env[key], 'Microsoft', 'Edge', 'Application', 'msedge.exe'),
      join(process.env[key], 'Google', 'Chrome', 'Application', 'chrome.exe')
    ] : []),
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/chromium', '/usr/bin/google-chrome', '/usr/bin/chromium-browser'
  ];
  for (const candidate of candidates) {
    try { await access(candidate); return candidate; } catch { /* Try the next installed browser. */ }
  }
  throw new Error('Supply --browser <path to an installed Chromium/Edge/Chrome executable>, or follow smoke/README.md for manual inspection.');
}

class Connection {
  constructor(socket) {
    this.socket = socket;
    this.nextId = 0;
    this.pending = new Map();
    socket.addEventListener('message', event => {
      const response = JSON.parse(event.data);
      const request = this.pending.get(response.id);
      if (!request) return;
      this.pending.delete(response.id);
      clearTimeout(request.timeout);
      if (response.error) request.reject(new Error(`${request.method}: ${response.error.message}`));
      else request.resolve(response.result);
    });
    socket.addEventListener('close', () => {
      for (const item of this.pending.values()) {
        clearTimeout(item.timeout);
        item.reject(new Error(`Browser closed during ${item.method}`));
      }
      this.pending.clear();
    });
  }

  send(method, params = {}, sessionId) {
    const id = ++this.nextId;
    return new Promise((resolve, reject) => {
      const timeout = setTimeout(() => {
        this.pending.delete(id);
        reject(new Error(`Timed out: ${method}`));
      }, 12000);
      this.pending.set(id, { method, resolve, reject, timeout });
      this.socket.send(JSON.stringify({ id, method, params, sessionId }));
    });
  }
}

// One owned process, one fresh profile, file:// documents, OS-assigned loopback CDP port.
export async function inBrowser(output, executable, callback) {
  const browser = await findBrowser(executable);
  const profile = await mkdtemp(join(resolve(output), 'profile-'));
  const child = spawn(browser, [
    `--user-data-dir=${profile}`, '--remote-debugging-address=127.0.0.1', '--remote-debugging-port=0',
    '--headless=new', '--disable-gpu', '--disable-background-networking', '--disable-component-update',
    '--disable-sync', '--disable-extensions', '--no-default-browser-check', '--no-first-run', 'about:blank'
  ], { windowsHide: true, stdio: ['ignore', 'ignore', 'pipe'] });
  let diagnostic = '';
  child.stderr.on('data', chunk => { diagnostic = (diagnostic + chunk.toString()).slice(-1600); });
  let finished = false;
  let spawnError;
  const exited = new Promise(resolve => {
    child.once('error', error => { spawnError = error; finished = true; resolve(); });
    child.once('exit', () => { finished = true; resolve(); });
  });
  let connection;
  let socket;
  let browserPid;
  try {
    let endpoint;
    for (let i = 0; i < 150 && !spawnError; i++) {
      try {
        const lines = (await readFile(join(profile, 'DevToolsActivePort'), 'utf8')).trim().split(/\r?\n/);
        if (/^\d+$/.test(lines[0]) && lines[1]?.startsWith('/devtools/browser/')) {
          endpoint = `ws://127.0.0.1:${lines[0]}${lines[1]}`;
          break;
        }
      } catch (error) { if (error.code !== 'ENOENT') throw error; }
      await delay(100);
    }
    if (!endpoint) throw spawnError || new Error(`No debugging endpoint in this run’s new profile. Exit ${child.exitCode}. ${diagnostic.replaceAll(profile, '<test-profile>')}`);
    socket = new WebSocket(endpoint);
    await new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error('Local browser connection timed out')), 8000);
      socket.addEventListener('open', () => { clearTimeout(timer); resolve(); }, { once: true });
      socket.addEventListener('error', () => { clearTimeout(timer); reject(new Error('Local browser connection failed')); }, { once: true });
    });
    connection = new Connection(socket);
    const { processInfo } = await connection.send('SystemInfo.getProcessInfo');
    browserPid = processInfo.find(item => item.type === 'browser')?.id;
    const { targetId } = await connection.send('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await connection.send('Target.attachToTarget', { targetId, flatten: true });
    const command = (method, params) => connection.send(method, params, sessionId);
    await command('Page.enable');
    const { product } = await connection.send('Browser.getVersion');
    await callback(command, { product, executable: basename(browser), launcherPid: child.pid, browserPid });
  } finally {
    if (connection && socket.readyState === WebSocket.OPEN) {
      try { await connection.send('Browser.close'); } catch { /* Some builds close the channel before the reply. */ }
    }
    socket?.close();
    if (!finished) await Promise.race([exited, delay(1800, null, { ref: false })]);
    if (!finished) {
      child.kill(); // Only this invocation’s process handle.
      await Promise.race([exited, delay(3500, null, { ref: false })]);
    }
    if (!finished) throw new Error('Owned browser has not exited; its profile was retained.');
    if (browserPid) {
      let stillRunning = true;
      for (let i = 0; i < 60; i++) {
        try { process.kill(browserPid, 0); } // Existence check, no signal delivered.
        catch (error) { if (error.code !== 'ESRCH') throw error; stillRunning = false; break; }
        await delay(100);
      }
      if (stillRunning) throw new Error('Browser did not finish exiting; its profile was retained.');
    }
    if (dirname(profile) !== resolve(output) || !basename(profile).startsWith('profile-')) throw new Error('Unexpected profile location');
    await rm(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 });
  }
}
