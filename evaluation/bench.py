"""Prepare paired runs and issue source-free observer materials. Python 3.10+."""
import argparse
import csv
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import re
import shutil
import struct
import tempfile
from contextlib import contextmanager
import zlib
import zipfile

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"
VIEWS = ("desktop", "mobile", "reflow")
DEVICES = VIEWS[:2]
SCORES = ("finish", "fit", "hierarchy", "interaction")
SHEET = ["id", "judge", "device", *SCORES, "human_impression", "confidence",
         "task_outcome", "access_barrier", "visual_evidence", "interaction_evidence",
         "access_evidence", "missing_reason"]
PAIR_SHEET = ["first", "second", "judge", "verdict", "observation", "missing_reason"]
LEDGER = ["id", "task", "batch", "arm", "status", "reason", "draft_minutes",
          "revision_minutes", "draft_tokens", "revision_tokens", "shared_tree_sha256",
          "shared_summary_sha256", "blind_check", "review_evidence",
          "desktop_missing", "mobile_missing", "reflow_missing"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def read_csv(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        require(r.fieldnames == fields, f"{path.name}: unexpected columns")
        rows = list(r)
    require(all(None not in row and None not in row.values() for row in rows),
            f"{path.name}: malformed row")
    return rows


def digest(data):
    return hashlib.sha256(data).hexdigest()


def stable(seed, domain, value):
    return digest(json.dumps([seed, domain, value], separators=(",", ":")).encode())


@contextmanager
def new_folder(target):
    target = target.resolve()
    require(not target.exists(), f"choose a new output directory: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = Path(tempfile.mkdtemp(prefix=".preparing-", dir=target.parent))
    try:
        yield temp
        require(not target.exists(), "output appeared during processing")
        temp.rename(target)
    finally:
        if temp.exists():
            shutil.rmtree(temp)


def relative_files(root):
    require(root.is_dir() and not root.is_symlink(), f"expected real directory {root}")
    items = {}
    for path in sorted(root.rglob("*")):
        require(not path.is_symlink() and not (getattr(path, "is_junction", lambda: False)()),
                "fixture/snapshot contains a link")
        if path.is_file():
            items[path.relative_to(root).as_posix()] = digest(path.read_bytes())
    return items


def fork_draft(project, summary, out):
    project = project.resolve()
    require(not out.resolve().is_relative_to(project), "fork destination inside draft")
    files = relative_files(project)
    require(files and summary.is_file() and summary.stat().st_size > 0, "missing draft or neutral summary")
    hashed_tree = digest(json.dumps(files, sort_keys=True).encode())
    hashed_summary = digest(summary.read_bytes())
    with new_folder(out) as temp:
        for arm in "AB":
            base = temp / arm
            shutil.copytree(project, base / "project")
            shutil.copyfile(summary, base / "summary.txt")
            require(relative_files(base / "project") == files and
                    digest((base / "summary.txt").read_bytes()) == hashed_summary,
                    "draft changed during copy")
        write_json(temp / "fork.json", {"shared_tree_sha256": hashed_tree,
                   "shared_summary_sha256": hashed_summary, "files": files})


def study_inputs(config):
    if config["designfirst"] == "0.1.1":
        require(config.get("locale", "en") == "en", "expected the English study corpus")
        return HERE
    # Historical IDs bind the original bytes. Read only data from the released
    # archive and never import or execute code from the supplied directory.
    source = os.environ.get("DESIGNFIRST_V010_SOURCE")
    require(source, "v0.1.0 replay requires DESIGNFIRST_V010_SOURCE pointing to the extracted v0.1.0 source root")
    old = Path(source) / "evaluation"
    for name, expected in (
        ("fixture_hashes.json", "62d730f16480d46440d193a2c08417c26e145bf3c04b70b14291c2aa2352ba8b"),
        ("judge-guide.txt", "0cd882d4fd95d8230d961b83c12fe919b9da399c1e0c7cbdbe5ac49fd3e5b34f"),
    ):
        require(digest((old / name).read_bytes()) == expected, f"v0.1.0 archive mismatch: {name}")
    return old


def lock_inputs(config):
    require(config["schema"] == 1 and config["designfirst"] in ("0.1.0", "0.1.1") and
            config["unslop"] == "heydamir/unslop@620163eedb3529d9cd23a3994ed8d287d06f760d",
            "unexpected method version")
    source = study_inputs(config)
    actual = relative_files(source / "fixtures")
    require(actual == read_json(source / "fixture_hashes.json"), "fixture checksum mismatch")
    for key in ("tasks", "judges"):
        seq = config[key]
        require(isinstance(seq, list) and seq and len(set(seq)) == len(seq), f"invalid {key}")
    require(all(re.fullmatch(r"[a-z][a-z0-9_-]*", t) and f"{t}/brief.json" in actual
                for t in config["tasks"]) and config["pilot_task"] in config["tasks"], "invalid task")
    require(all(isinstance(j, str) and re.fullmatch(r"\d{1,6}", j) for j in config["judges"]),
            "use anonymous numeric judge IDs")
    require(type(config["batches"]) is int and config["batches"] >= 1, "invalid batches")
    for key in ("draft_minutes", "revision_minutes"):
        require(type(config[key]) in (int, float) and math.isfinite(config[key]) and
                config[key] > 0, "invalid budget")
    require(config["external_feedback_rounds"] == 0 and config["preference"] == "automatic",
            "main protocol requires automatic preference and zero external feedback")
    require(set(config["views"]) == set(VIEWS), "three named views required")
    for size in config["views"].values():
        require(len(size) == 2 and all(type(n) is int and 1 <= n <= 4096 for n in size),
                "invalid viewport size")
    require(set(config["environment"]) == set(read_json(HERE / "protocol.json")["environment"])
            and all(isinstance(v, str) and v.strip() for v in config["environment"].values()),
            "record environment values or unavailable")
    return actual


def assignments(config, phase, seed, synthetic, assets):
    require(phase in {"pilot", "formal"} and type(seed) is int and type(synthetic) is bool,
            "invalid plan phase, seed or provenance")
    tasks = [config["pilot_task"]] if phase == "pilot" else config["tasks"]
    batches = 1 if phase == "pilot" else config["batches"]
    lock = digest(json.dumps([config, assets], sort_keys=True, separators=(",", ":")).encode())
    scope = [phase, "synthetic" if synthetic else "observations", seed, lock]
    rows, used = [], set()
    for task, batch, arm in itertools.product(tasks, range(1, batches+1), "ABC"):
        key = [task, batch, arm]
        code = str(int(stable(scope, "anonymous-id", key), 16) % 10**12).zfill(12)
        require(code not in used, "ID collision; choose a different seed")
        used.add(code)
        rows.append(dict(id=code, task=task, batch=str(batch), arm=arm))
    return rows


def plan_batch(config, phase, seed, out, synthetic=False):
    assets = lock_inputs(config)
    rows = assignments(config, phase, seed, synthetic, assets)
    data = dict(config=config, phase=phase, seed=seed, synthetic=synthetic,
                fixture_hashes=assets, rows=rows)
    with new_folder(out) as temp:
        write_json(temp / "plan.json", data)
        write_csv(temp / "receipts.csv", LEDGER,
                  [dict(row, status="pending", draft_tokens="unavailable",
                        revision_tokens="unavailable") for row in rows])
        (temp / "captures").mkdir()
        (temp / "evidence").mkdir()
    return data


def load_plan(folder):
    data = read_json(folder / "plan.json")
    require(lock_inputs(data["config"]) == data["fixture_hashes"], "asset lock changed")
    expected = assignments(data["config"], data["phase"], data["seed"], data["synthetic"], data["fixture_hashes"])
    require(data["rows"] == expected, "plan assignment disagrees with locked protocol, phase or seed")
    return data


def number(value):
    x = float(value)
    require(math.isfinite(x) and x >= 0, "cost must be finite and nonnegative")
    return x


def receipts(folder, data):
    raw = read_csv(folder / "receipts.csv", LEDGER)
    entries = {r["id"]: r for r in raw}
    require(len(raw) == len(entries) == len(data["rows"]), "receipt coverage mismatch")
    shared = {}
    for slot in data["rows"]:
        row = entries[slot["id"]]
        require(all(row[k] == v for k, v in slot.items()), "receipt ID or assignment changed")
        status = row["status"]
        require(status in {"ready", "failed", "infrastructure"}, f"{row['id']}: incomplete status")
        require(status == "ready" or row["reason"].strip(), "missing delivery reason")
        for stage in ["draft", "revision"]:
            number(row[stage + "_minutes"])
            tokens = row[stage + "_tokens"]
            require(tokens == "unavailable" or tokens.isdigit(), "invalid token count")
        if slot["arm"] in "AB":
            hashes = (row["shared_tree_sha256"], row["shared_summary_sha256"])
            require(all(re.fullmatch("[0-9a-f]{64}", h) for h in hashes) or
                    status != "ready" and hashes == ("", ""), "missing shared copy digests")
            shared_key = (slot["task"], slot["batch"])
            value = (*hashes, number(row["draft_minutes"]), row["draft_tokens"])
            require(shared.setdefault(shared_key, value) == value, "A/B draft costs or hashes differ")
        if status == "ready":
            require(row["blind_check"] == "checked", "operator pixel/kiosk blind check required")
            evidence = folder / "evidence" / (row["id"] + ".txt")
            require(row["review_evidence"] == evidence.name and evidence.is_file() and
                    evidence.stat().st_size > 0, "missing private revision evidence")
    return entries


def clean_png(raw, size):
    """Strip ancillary chunks, bound decompression, verify scanline framing; emit canonical RGB(A) PNG."""
    signature = b"\x89PNG\r\n\x1a\n"
    require(raw[:8] == signature and len(raw) < 100_000_000, "invalid PNG")
    offset, header, end, body = 8, None, False, bytearray()
    while offset < len(raw):
        require(len(raw) - offset >= 12, "truncated PNG")
        n, tag = struct.unpack_from(">I4s", raw, offset)
        start = offset + 8
        offset = start+n+4
        require(offset <= len(raw), "truncated chunk")
        chunk = raw[start:start+n]
        crc = struct.unpack(">I", raw[offset-4:offset])[0]
        require(zlib.crc32(tag+chunk) == crc, "PNG checksum mismatch")
        require(header is not None or tag == b"IHDR", "missing PNG header")
        if tag == b"IHDR":
            require(header is None and n == 13, "invalid PNG header")
            width, height, depth, color, comp, filt, inter = struct.unpack(">IIBBBBB", chunk)
            require([width, height] == list(size) and depth == 8 and color in (2, 6) and
                    (comp, filt, inter) == (0, 0, 0), "expected viewport-size RGB/RGBA screenshot, DPR 1")
            header = chunk
        elif tag == b"IDAT":
            body.extend(chunk)
        elif tag == b"IEND":
            require(n == 0 and offset == len(raw), "trailing PNG data")
            end = True
        else:
            require(tag[:1].islower() and tag not in (b"acTL", b"fcTL", b"fdAT", b"tRNS"),
                    "unsupported critical, transparency or animation chunk")
    require(end and body, "incomplete PNG")
    stride = width * (4 if color == 6 else 3) + 1
    decoder = zlib.decompressobj()
    pixels = decoder.decompress(body, height * stride + 1)
    require(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and
            len(pixels) == height * stride and all(x <= 4 for x in pixels[::stride]),
            "invalid or oversized compressed image")

    def block(tag, content):
        return struct.pack(">I", len(content)) + tag + content + struct.pack(">I", zlib.crc32(tag + content))

    return signature + block(b"IHDR", header) + block(b"IDAT", zlib.compress(pixels, 9)) + block(b"IEND", b"")


def pair_ids(data):
    pairs = []
    for left, right in itertools.combinations(data["rows"], 2):
        if left["arm"] == right["arm"] and (left["task"] == right["task"] or left["batch"] == right["batch"]):
            a, b = sorted([left["id"], right["id"]])
            pairs.append((a, b))
    return pairs


def prepare_judges(folder, out):
    data = load_plan(folder)
    ledger = receipts(folder, data)
    historical = data["config"]["designfirst"] == "0.1.0"
    source = study_inputs(data["config"])
    # These original substitutions are part of archived judge ZIP bytes.
    substitutions = (
        [("copy.json", "约定的原文"), ("jobs.json", "约定的物品清单"),
         ("gauges.csv", "约定的观测数据"), ("snapshot/index.html 的逐字节副本", "原有借阅页")]
        if historical else
        [("copy.json", "the supplied article"), ("jobs.json", "the supplied inventory"),
         ("gauges.csv", "the supplied readings"), ("a byte-for-byte copy of snapshot/index.html", "the original loan page")]
    )
    require(not out.resolve().is_relative_to(folder.resolve()) and
            not folder.resolve().is_relative_to(out.resolve()), "keep key and judge output physically separate")
    with new_folder(out) as target:
        shots = target / "views"
        shots.mkdir()
        briefs = {}
        for slot in sorted(data["rows"], key=lambda s: s["id"]):
            code = slot["id"]
            brief = read_json(source / "fixtures" / slot["task"] / "brief.json")
            briefs[code] = brief
            if ledger[code]["status"] != "ready":
                continue
            dst = shots / code
            dst.mkdir()
            for view, size in data["config"]["views"].items():
                capture = folder / "captures" / code / (view + ".png")
                if ledger[code][view+"_missing"].strip():
                    require(not capture.exists(), "both capture and missing evidence recorded")
                    continue
                (dst / (view + ".png")).write_bytes(clean_png(capture.read_bytes(), size))
        for judge in data["config"]["judges"]:
            base = target / judge
            base.mkdir()
            seq = sorted(briefs, key=lambda i: stable(data["seed"], ["order", judge], i))
            cards = [dict(id=i, title=briefs[i]["title"], brief=briefs[i]["brief"],
                          endpoint=briefs[i]["endpoint"], states=briefs[i]["states"],
                          boundary=briefs[i]["boundary"], available=ledger[i]["status"] == "ready",
                          views=[v for v in VIEWS if (shots / i / (v + ".png")).is_file()]) for i in seq]
            for card in cards:
                for old, new in substitutions:
                    card["brief"] = card["brief"].replace(old, new)
            write_json(base / "tasks.json", cards)
            write_csv(base / "scores.csv", SHEET,
                      (dict(id=i, judge=judge, device=d) for i in seq for d in DEVICES))
            pairs = sorted(pair_ids(data), key=lambda p: stable(data["seed"], ["comparisons", judge], p))
            ordered = [p if int(stable(data["seed"], ["left", judge], p), 16) % 2 else p[::-1] for p in pairs]
            write_csv(base / "structures.csv", PAIR_SHEET,
                      (dict(first=a, second=b, judge=judge) for a, b in ordered))
        shutil.copyfile(source / "judge-guide.txt", target / "guide.txt")
        if data["synthetic"]:
            notice = "合成测试数据，仅供管道测试。" if historical else "Synthetic test data for pipeline testing only."
            (target / "SYNTHETIC.txt").write_text(notice + "\n", encoding="utf-8")
        for judge in data["config"]["judges"]:
            common = [target / "guide.txt", *shots.rglob("*.png")]
            if data["synthetic"]:
                common.append(target / "SYNTHETIC.txt")
            files = sorted([*common, *(target / judge).iterdir()])
            with zipfile.ZipFile(target / (judge + ".zip"), "x") as archive:
                for f in files:
                    info = zipfile.ZipInfo(f.relative_to(target).as_posix(), (2000, 1, 1, 0, 0, 0))
                    info.create_system = 3
                    info.external_attr = 0o100644 << 16
                    archive.writestr(info, f.read_bytes())
        # Neutralize timestamp metadata for transport, including directories.
        for path in sorted(target.rglob("*"), key=lambda p: len(p.parts), reverse=True):
            os.utime(path, (946684800, 946684800))
        os.utime(target, (946684800, 946684800))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser("plan")
    make.add_argument("--config", type=Path, default=HERE / "protocol.json")
    make.add_argument("--phase", choices=["pilot", "formal"], required=True)
    make.add_argument("--seed", type=int, required=True)
    make.add_argument("--synthetic", action="store_true")
    make.add_argument("--out", type=Path, required=True)
    fork = sub.add_parser("fork")
    fork.add_argument("--project", type=Path, required=True)
    fork.add_argument("--summary", type=Path, required=True)
    fork.add_argument("--out", type=Path, required=True)
    blind = sub.add_parser("pack")
    blind.add_argument("--private", type=Path, required=True)
    blind.add_argument("--out", type=Path, required=True)
    report = sub.add_parser("summarize")
    report.add_argument("--private", type=Path, required=True)
    report.add_argument("--judges", type=Path, required=True)
    report.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    if a.command == "plan":
        plan_batch(read_json(a.config), a.phase, a.seed, a.out, a.synthetic)
    elif a.command == "fork":
        fork_draft(a.project, a.summary, a.out)
    elif a.command == "pack":
        prepare_judges(a.private, a.out)
    else:
        from scores import summarize
        summarize(a.private, a.judges, a.out)


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ValueError, TypeError, zlib.error) as e:
        raise SystemExit(str(e)) from None
