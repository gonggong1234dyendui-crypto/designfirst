"""Optional real Codex discovery and one explicit invocation in a prepared trial project."""
import argparse
import json
from pathlib import Path
from queue import Empty, Queue
import re
import shutil
import subprocess
import sys
from threading import Thread
import time


def read_events(stream, queue):
    try:
        for line in stream:
            queue.put(json.loads(line))
    finally:
        queue.put(None)


PROMPTS = {
    "en": ("Use $designfirst. Only check skill loading and the scope of a small repair. "
           "Do not edit files or call tools. Identify the specific transit example in the skill "
           "that explains discarding a layout direction. Give one repeatable check for fixing "
           "only a long reservation button on a narrow screen. Answer in English in two sentences."),
    "zh-CN": ("使用 $designfirst。本次只核对技能加载和小改动的适用范围，不修改文件，不调用工具。"
              "从你加载的技能正文中找出用来说明放弃一个排版方向的具体交通场景。"
              "再为只修窄屏预约长按钮举一个可回归的检查。用中文，两句话。"),
}


def identifies_example(response, lang):
    if lang == "zh-CN":
        return "换乘" in response and any(s in response for s in ("班车", "车次", "哪一班", "班次"))
    return bool(re.search(r"\b(?:transfers?|connections?|interchanges?)\b", response, re.I)
                and re.search(r"\b(?:bus(?:es)?|departures?|trains?|trams?|trips?|routes?)\b", response, re.I))


def run_session(project, prompt=None):
    exe = shutil.which("codex")
    if not exe:
        raise ValueError("codex executable unavailable")
    project = project.resolve(strict=True)
    skill_path = (project / ".agents/skills/designfirst/SKILL.md").resolve(strict=True)
    # Scope trust to our selected project in this child only. No persisted trust or daemon.
    setting = f'projects.{json.dumps(str(project))}.trust_level="trusted"'
    proc = subprocess.Popen([exe, "--no-daemon", "app-server", "--stdio", "-c", setting],
                            cwd=project, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, encoding="utf-8")
    queue = Queue()
    Thread(target=read_events, args=(proc.stdout, queue), daemon=True).start()
    replies = []
    sequence = 0

    def send(message):
        proc.stdin.write(json.dumps(message) + "\n")
        proc.stdin.flush()

    def wait_for(predicate, seconds):
        end = time.monotonic() + seconds
        while True:
            remaining = end - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Codex response timed out")
            try:
                event = queue.get(timeout=remaining)
            except Empty as exc:
                raise TimeoutError("Codex response timed out") from exc
            if event is None:
                raise RuntimeError("Codex stdio closed")
            if event.get("method") == "item/completed":
                item = event["params"]["item"]
                if item["type"] == "agentMessage":
                    replies.append(item["text"])
            if predicate(event):
                return event

    def request(method, params):
        nonlocal sequence
        sequence += 1
        send({"id": sequence, "method": method, "params": params})
        reply = wait_for(lambda event: event.get("id") == sequence and "method" not in event, 45)
        if "error" in reply:
            raise RuntimeError(f"{method}: {reply['error'].get('message')}")
        return reply["result"]

    try:
        request("initialize", {"clientInfo": {"name": "designfirst_test", "version": "0.1.1"}})
        send({"method": "initialized"})
        inventory = request("skills/list", {"cwds": [str(project)], "forceReload": True})
        matches = [s for row in inventory["data"] for s in row["skills"]
                   if s["name"] == "designfirst" and s["enabled"] and Path(s["path"]).resolve() == skill_path]
        if len(matches) != 1:
            raise ValueError("project skill not found at its installed path")
        selected = matches[0]
        print(f"DISCOVERED {selected['scope']} .agents/skills/designfirst/SKILL.md", flush=True)
        if prompt is None:
            return
        thread = request("thread/start", {"cwd": str(project), "ephemeral": True,
                                         "sandbox": "read-only", "approvalPolicy": "never"})
        thread_id = thread["thread"]["id"]
        started = request("turn/start", {"threadId": thread_id, "input": [
            {"type": "text", "text": prompt},
            {"type": "skill", "name": selected["name"], "path": selected["path"]}]})
        turn_id = started["turn"]["id"]
        event = wait_for(lambda e: e.get("method") == "turn/completed"
                         and e["params"]["turn"]["id"] == turn_id, 120)
        turn = event["params"]["turn"]
        if turn["status"] != "completed":
            raise RuntimeError(f"model turn {turn['status']}: {turn.get('error')}")
        return "\n".join(replies)
    finally:
        proc.stdin.close()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.terminate()
            proc.wait(timeout=10)


def probe(project, invoke, lang="en"):
    response = run_session(project, PROMPTS[lang] if invoke else None)
    if invoke:
        print(response, flush=True)
        if not identifies_example(response, lang):
            raise ValueError("response did not identify the distinguishing example; inspect manually")
        print("INVOKED explicit skill input; entry-specific example returned.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--invoke", action="store_true", help="send one short prompt to the configured model")
    parser.add_argument("--lang", choices=PROMPTS, default="en", help="language of the optional invocation")
    args = parser.parse_args()
    try:
        probe(args.project, args.invoke, args.lang)
    except (OSError, ValueError, RuntimeError, KeyError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
