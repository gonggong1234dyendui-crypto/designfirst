import assert from 'node:assert/strict';
import { mkdir, mkdtemp, writeFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';
import { setTimeout as delay } from 'node:timers/promises';
import { inBrowser } from './browser.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const { values } = parseArgs({ options: {
  browser: { type: 'string' }, out: { type: 'string' }, study: { type: 'boolean' }
} });
const parent = resolve(values.out ?? join(here, '..', 'local-evidence', 'smoke'));
await mkdir(parent, { recursive: true });
const output = await mkdtemp(join(parent, 'run-'));
const report = { started: new Date().toISOString(), node: process.version,
  mode: values.study ? 'exploration' : 'full replay', screenshots: [], measurements: {}, checks: [] };
console.log(`Evidence: ${output}`);

try {
  await inBrowser(output, values.browser, async (command, environment) => {
    report.browser = environment;
    const evaluate = async expression => {
      const result = await command('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
      if (result.exceptionDetails) throw new Error(result.exceptionDetails.exception?.description ?? result.exceptionDetails.text);
      return result.result.value;
    };
    let viewport;
    const resize = async (width, height) => {
      viewport = { width, height };
      await command('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
    };
    const open = async (file, selector, search = '') => {
      const url = pathToFileURL(join(here, file));
      url.search = search;
      const result = await command('Page.navigate', { url: url.href });
      if (result.errorText) throw new Error(result.errorText);
      for (let i = 0; i < 80; i++) {
        if (await evaluate(`location.href === ${JSON.stringify(url.href)} && document.readyState === 'complete' && Boolean(document.querySelector(${JSON.stringify(selector)}))`)) return;
        await delay(50);
      }
      throw new Error(`Missing ${selector} in ${file}`);
    };
    const capture = async (name, state) => {
      await evaluate('new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))');
      const { data } = await command('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
      await writeFile(join(output, `${name}.png`), Buffer.from(data, 'base64'));
      report.screenshots.push({ file: `${name}.png`, viewport: { ...viewport }, state, pixelReview: 'requires separate observer note' });
    };
    const check = (label, condition) => { assert.ok(condition, label); report.checks.push(label); };
    const keys = { Tab: 9, Enter: 13, Escape: 27, Backspace: 8 };
    const press = async key => {
      const down = key === 'Enter' ? { type: 'keyDown', text: '\r', unmodifiedText: '\r' } : { type: 'rawKeyDown' };
      const physical = { key, code: key, windowsVirtualKeyCode: keys[key] };
      await command('Input.dispatchKeyEvent', { ...down, ...physical });
      await command('Input.dispatchKeyEvent', { type: 'keyUp', ...physical });
    };
    const click = async selector => {
      const point = await evaluate(`(() => { const el = document.querySelector(${JSON.stringify(selector)}); el.scrollIntoView({block: 'nearest'}); const b = el.getBoundingClientRect(); return { x: b.left + b.width/2, y: b.top + b.height/2 }; })()`);
      await command('Input.dispatchMouseEvent', { type: 'mousePressed', ...point, button: 'left', clickCount: 1 });
      await command('Input.dispatchMouseEvent', { type: 'mouseReleased', ...point, button: 'left', clickCount: 1 });
    };
    const fits = () => evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth');
    const metrics = () => evaluate(`Array.from(document.querySelectorAll('article')).map(article => {
      const term = article.querySelector('h2'); const description = article.querySelector('p');
      const range = document.createRange(); range.selectNodeContents(term);
      const lines = new Set(Array.from(range.getClientRects(), rect => Math.round(rect.top)));
      return { term: term.textContent, titleLines: lines.size, descriptionTop: Math.round(description.getBoundingClientRect().top) };
    })`);
    for (const [width, height] of [[1440,900], [680,780]]) {
      await resize(width, height);
      for (const layout of ['spread', 'rows']) {
        await open('notes/study.html', 'article h2', `layout=${layout}`);
        report.measurements[`${layout}-${width}`] = await metrics();
        check(`Three entries fit the ${layout} study at ${width}px`, await fits() && (await metrics()).length === 3);
        await capture(`study-${layout}-${width}`, `Composition study: ${layout}`);
      }
    }
    const spread = report.measurements['spread-680'];
    const rows = report.measurements['rows-680'];
    check('At intermediate width the spread splits the long heading across more lines than the short heading', spread[1].titleLines > spread[0].titleLines);
    check('Row definition starts beside its own heading at intermediate width', Math.abs(rows[1].descriptionTop - await evaluate("Math.round(document.querySelectorAll('article h2')[1].getBoundingClientRect().top)")) <= 2);
    await resize(320, 700);
    await open('transfer/index.html', 'work-order button');
    await press('Tab');
    check('Frozen component snapshot reproduces 320px overflow', !(await fits()));
    check('Tab reaches the baseline submit action', await evaluate("document.activeElement.type === 'submit'"));
    await capture('transfer-before-320', 'Frozen work order, submit focused');
    if (!values.study) {
      const { playFinal } = await import('./scenarios.mjs');
      await playFinal({ command, evaluate, resize, open, capture, check, press, click, fits, report });
    }
  });
  report.status = 'passed';
} catch (error) {
  report.status = 'failed';
  report.error = error.message;
  console.error(error.message);
  process.exitCode = 1;
} finally {
  await writeFile(join(output, 'results.json'), JSON.stringify(report, null, 2) + '\n');
  console.log(`${report.status}: ${report.checks.length} assertions; ${report.screenshots.length} PNGs.`);
}
