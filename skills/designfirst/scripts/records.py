"""Create, attach evidence to, and check one local DesignFirst run. Standard library only."""

import argparse
import hashlib
import json
from pathlib import Path, PureWindowsPath
import re
import stat
import sys
import uuid


class Invalid(ValueError):
    """A record cannot be checked against the format."""


def require(condition, message):
    if not condition:
        raise Invalid(message)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path):
    with path.open(encoding="utf-8-sig") as stream:
        return json.load(stream, object_pairs_hook=unique_keys)


def fields(value, required, where):
    require(isinstance(value, dict), f"{where}: expected an object")
    expected = set(required.split())
    missing = sorted(expected - value.keys())
    extra = sorted(value.keys() - expected)
    require(not missing and not extra, f"{where}: missing {missing}, unexpected {extra}")


def words(value, where):
    require(isinstance(value, str) and value.strip(), f"{where}: expected nonempty text")
    return value


def texts(mapping, keys, where):
    for key in keys.split():
        words(mapping[key], f"{where}.{key}")


def items(value, where, nonempty=True):
    require(isinstance(value, list) and (value or not nonempty), f"{where}: expected a list")
    return value


def one_of(value, allowed, where):
    require(value in allowed.split(), f"{where}: expected one of {allowed}")


def leaf(name):
    words(name, "filename")
    windows_path = PureWindowsPath(name)
    require(name not in (".", "..") and windows_path.name == name and
            not re.search(r'[<>:"/\\|?*\x00-\x1f]', name) and
            not name.endswith((" ", ".")) and
            not re.match(r"^(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[1-9¹²³])(?:\.|$)", name, re.I),
            f"expected a portable filename: {name!r}")
    return name


def ordinary(path, directory=False):
    info = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    require(kind(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 0x400,
            f"expected an ordinary {'directory' if directory else 'file'}: {path.name}")


def initialize(run, mode):
    template = Path(__file__).resolve().parents[1] / "assets" / f"record-{mode}.json"
    record = read_json(template)
    record["run_id"] = uuid.uuid4().hex
    run.mkdir(parents=True, exist_ok=False)
    (run / "files").mkdir()
    (run / ".run.json").write_text(json.dumps({"run_id": record["run_id"], "mode": mode}), encoding="utf-8")
    (run / "record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return {"status": "created", "record": str(run / "record.json")}


def open_run(path):
    require(path.name == "record.json", "expected RUN_DIR/record.json")
    root = path.parent
    ordinary(root, directory=True)
    ordinary(root / "files", directory=True)
    ordinary(root / ".run.json")
    ordinary(path)
    marker = read_json(root / ".run.json")
    record = read_json(path)
    fields(marker, "mode run_id", ".run.json")
    require(isinstance(record, dict), "record: expected an object")
    require(isinstance(marker["run_id"], str) and re.fullmatch("[0-9a-f]{32}", marker["run_id"]),
            ".run.json: invalid run_id")
    one_of(marker["mode"], "full compact", "mode")
    require(all(record.get(key) == value for key, value in marker.items()), "record does not belong to this run")
    return record


def stream_digest(source, destination=None):
    digest = hashlib.sha256()
    with source.open("rb") as stream:
        for block in iter(lambda: stream.read(128 * 1024), b""):
            digest.update(block)
            if destination is not None:
                destination.write(block)
    return digest.hexdigest()


def attach(record_path, source, name):
    record = open_run(record_path)
    ordinary(source)
    require(source.stat().st_size > 0, "empty attachment")
    path = Path("files") / leaf(source.name if name is None else name)
    target = record_path.parent / path
    output = target.open("xb")
    try:
        with output:
            digest = stream_digest(source, output)
    except BaseException:
        target.unlink()
        raise
    return {"path": path.as_posix(), "sha256": digest, "run_id": record["run_id"]}


class Checker:
    def __init__(self, path):
        self.record = open_run(path)
        self.root = path.parent
        self.limits = []
        self.issues = []
        self.directions = []

    def artifact(self, reference, where, image=False):
        fields(reference, "path sha256 run_id", where)
        path = words(reference["path"], where + ".path")
        parts = path.split("/")
        require(len(parts) == 2 and parts[0] == "files", f"{where}: expected files/NAME")
        file = self.root / "files" / leaf(parts[1])
        require(reference["run_id"] == self.record["run_id"], f"{where}: reference from a different run")
        ordinary(file)
        require(file.stat().st_size > 0, f"{where}: empty file")
        require(reference["sha256"] == stream_digest(file), f"{where}: file digest changed")
        if image:
            with file.open("rb") as stream:
                header = stream.read(12)
            require(header.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"GIF87a", b"GIF89a")) or
                    (header.startswith(b"RIFF") and header[8:] == b"WEBP"), f"{where}: expected a raster image")

    def full_design(self):
        r = self.record
        fields(r["brief"], "content task edge", "brief")
        texts(r["brief"], "content task edge", "brief")
        texts(r, "question reject_if", "record")
        for option in items(r["directions"], "directions"):
            fields(option, "id difference prototype", "direction")
            texts(option, "id difference", "direction")
            require(option["id"] not in self.directions, "duplicate direction id")
            self.directions.append(option["id"])
            self.artifact(option["prototype"], "prototype " + option["id"])
        self.decision()
        fields(r["trial"], "changed conclusion", "trial")
        texts(r["trial"], "changed conclusion", "trial")
        handoff = r["handoff"]
        fields(handoff, "order states responsive preserve flexible acceptance open", "handoff")
        texts(handoff, "order states responsive preserve flexible acceptance", "handoff")
        for item in items(handoff["open"], "handoff.open", nonempty=False):
            words(item, "handoff.open")

    def decision(self):
        d = self.record["decision"]
        fields(d, "via asked response signal recommended reason selected", "decision")
        texts(d, "via signal recommended reason selected", "decision")
        one_of(d["via"], "fixed reply custom skip authorized unattended designer", "decision.via")
        require(d["recommended"] in self.directions and d["selected"] in self.directions,
                "decision: point to existing prototype ids")
        require((len(self.directions) == 1) == (d["via"] == "fixed"),
                "use fixed with a single direction and record the constraint")
        require(d["asked"] is (d["via"] in ("reply", "skip", "custom")), "decision: inconsistent asked/reply")
        expected_response = None
        if d["via"] == "skip":
            expected_response = "skip"
        elif d["via"] in ("reply", "custom"):
            expected_response = d["selected"]
        require(d["response"] == expected_response, "decision: selected direction inconsistent with response")
        if d["via"] not in ("reply", "custom"):
            require(d["selected"] == d["recommended"], "decision: use the recorded recommendation")

    def visual(self, value, label, final):
        status = value.get("status") if isinstance(value, dict) else None
        one_of(status, "reviewed captured unavailable", label + ".visual.status")
        if status == "reviewed":
            fields(value, "status outcome screenshot observer observation", label + ".visual")
            texts(value, "observer observation", label + ".visual")
            self.artifact(value["screenshot"], label + ".screenshot", image=True)
            one_of(value["outcome"], "pass issue", label + ".visual.outcome")
            if final and value["outcome"] == "issue":
                self.issues.append(f"{label}: {value['observation']}")
            return
        keys = "status outcome reason manual"
        if status == "captured":
            keys += " screenshot"
        fields(value, keys, label + ".visual")
        require(value["outcome"] == "unknown", f"{label}: pixels not reviewed, expected unknown")
        texts(value, "reason manual", label + ".visual")
        if status == "captured":
            self.artifact(value["screenshot"], label + ".screenshot", image=True)
        self.limits.append(f"{label} visual/{status}: {value['reason']} ({value['manual']})")

    def behavior(self, value, label, final):
        fields(value, "action method outcome detail", label + ".behavior")
        texts(value, "action detail", label + ".behavior")
        one_of(value["method"], "browser keyboard human static unavailable", label + ".behavior.method")
        one_of(value["outcome"], "pass issue unknown", label + ".behavior.outcome")
        if value["method"] in ("static", "unavailable"):
            require(value["outcome"] == "unknown", f"{label}: actual behavior unverified")
        if value["outcome"] == "unknown":
            self.limits.append(f"{label} behavior: {value['detail']}")
        elif final and value["outcome"] == "issue":
            self.issues.append(f"{label}: {value['detail']}")

    def checks(self, full, handoff_only):
        entries = items(self.record["checks"], "checks")
        seen = set()
        selected_prototype = False
        for idx, entry in enumerate(entries, 1):
            keys = "stage state viewport visual behavior" + (" direction" if full else "")
            fields(entry, keys, f"check {idx}")
            stage = entry["stage"]
            one_of(stage, "prototype implementation" if full else "implementation", "check.stage")
            final = stage == "implementation"
            if handoff_only and final:
                continue
            state = words(entry["state"], "check.state")
            size = items(entry["viewport"], "check.viewport")
            require(len(size) == 2 and all(type(n) is int and n > 0 for n in size),
                    "viewport: give CSS pixel width and height")
            seen.add((stage, state, tuple(size)))
            if full:
                require(entry["direction"] in self.directions, "check: unknown direction")
                chosen = entry["direction"] == self.record["decision"]["selected"]
                if final:
                    require(chosen, "implementation check belongs to another direction")
                elif chosen:
                    selected_prototype = True
            label = f"{stage}/{state} {size[0]}x{size[1]}"
            self.visual(entry["visual"], label, final)
            self.behavior(entry["behavior"], label, final)
        if full:
            if not handoff_only:
                require({stage for stage, _, _ in seen} == {"prototype", "implementation"},
                        "check both prototype and implementation, recording any limits")
            require(selected_prototype, "record what was checked or unavailable for the selected prototype")
        else:
            require(len(seen) >= 2, "compact: check the failure point and an adjacent viewport or state")

    def review(self):
        r = self.record["review"]
        context = r.get("context") if isinstance(r, dict) else None
        one_of(context, "self inherited-agent fresh-agent human none", "review.context")
        if context == "fresh-agent":
            fields(r, "context note history inputs", "review")
            require(r["history"] == "separate", "fresh review requires separate history")
            for item in items(r["inputs"], "review.inputs"):
                one_of(item, "brief task assets screenshots build", "review.inputs")
        else:
            fields(r, "context note", "review")
        words(r["note"], "review.note")
        if context == "none":
            self.limits.append("review: " + r["note"])
        return context

    def check(self, stage):
        r = self.record
        full = r["mode"] == "full"
        require(full or stage == "delivery", "handoff stage is only used with full mode")
        base = "schema mode run_id environment checks review "
        fields(r, base + ("brief question reject_if directions decision trial handoff" if full else
                          "reproduction change"), "record")
        require(type(r["schema"]) is int and r["schema"] == 1, "unsupported record schema")
        words(r["environment"], "environment")
        if full:
            self.full_design()
        else:
            texts(r, "reproduction change", "record")
        self.checks(full, stage == "handoff")
        context = self.review()
        status = "pass"
        if self.limits:
            status = "degraded"
        if self.issues:
            status = "issues"
        return {"status": status, "stage": stage, "mode": r["mode"], "review": context,
                "limitations": self.limits, "issues": self.issues}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="create an exclusive new run directory")
    init.add_argument("directory", type=Path)
    init.add_argument("--mode", required=True, choices=["full", "compact"])
    add = commands.add_parser("attach", help="copy a file without replacement and print its reference")
    add.add_argument("record", type=Path)
    add.add_argument("source", type=Path)
    add.add_argument("--name")
    check = commands.add_parser("check", help="validate one completed record")
    check.add_argument("record", type=Path)
    check.add_argument("--stage", choices=["handoff", "delivery"], default="delivery")
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            result = initialize(args.directory, args.mode)
        elif args.command == "attach":
            result = attach(args.record, args.source, args.name)
        else:
            result = Checker(args.record).check(args.stage)
    except (OSError, ValueError, RecursionError) as exc:
        result = {"status": "invalid", "reason": str(exc)}
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return {"invalid": 1, "issues": 2}.get(result.get("status"), 0)


if __name__ == "__main__":
    sys.exit(main())
