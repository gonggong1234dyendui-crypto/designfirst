"""Offline synthetic pipeline tests. Never invoke generation, a model, or a browser."""
import csv
from decimal import Decimal
import json
import os
from pathlib import Path
import re
import struct
import tempfile
import unittest
from unittest.mock import patch
import zlib
import zipfile

import bench as b
import scores


def fake_png(size):
    w, h = size
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    header = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) +
            chunk(b"tEXt", b"Software\x00Unslop DesignFirst Codex; operator=PRIVATE") +
            chunk(b"IDAT", zlib.compress(bytes(h * (w * 3 + 1)))) + chunk(b"IEND", b""))


class Benchmark(unittest.TestCase):
    protocol = b.HERE / "protocol.json"

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.config = b.read_json(self.protocol)

    def plan(self, phase="pilot", target="operator", seed=4291):
        folder = self.root / target
        plan = b.plan_batch(self.config, phase, seed, folder, synthetic=True)
        return folder, plan

    def fill_receipts(self, folder, plan, exceptional=None):
        rows = b.read_csv(folder / "receipts.csv", b.LEDGER)
        for row in rows:
            status = (exceptional or {}).get(row["arm"], "ready")
            row.update(status=status, reason="" if status == "ready" else "synthetic " + status,
                       draft_minutes="24", revision_minutes="17" if row["arm"] == "C" else "16")
            if row["arm"] in "AB":
                row.update(shared_tree_sha256="e"*64, shared_summary_sha256="d"*64)
            if status == "ready":
                row.update(blind_check="checked", review_evidence=row["id"]+".txt")
                (folder / "evidence" / row["review_evidence"]).write_text("PRIVATE synthetic revision proof")
                shots = folder / "captures" / row["id"]
                shots.mkdir()
                for view, size in plan["config"]["views"].items():
                    (shots / (view+".png")).write_bytes(fake_png(size))
        b.write_csv(folder / "receipts.csv", b.LEDGER, rows)
        return rows

    def stage(self, exceptional=None):
        self.config["views"] = dict(desktop=[16, 12], mobile=[8, 10], reflow=[7, 10])
        folder, plan = self.plan()
        rows = self.fill_receipts(folder, plan, exceptional)
        out = self.root / "observers"
        b.prepare_judges(folder, out)
        return folder, plan, rows, out

    def grade(self, path, data, receipts, missing=None):
        ledger = {r["id"]: r for r in receipts}
        evidence = "Synthetic test data"
        missing_reason = "Synthetic missing observation"
        for j in data["config"]["judges"]:
            sheet = path / j / "scores.csv"
            rows = b.read_csv(sheet, b.SHEET)
            for r in rows:
                entry = ledger[r["id"]]
                if entry["status"] == "ready" and (entry["arm"], j, r["device"]) != missing:
                    for k in b.SCORES:
                        r[k] = "4"
                    r.update(human_impression="unsure", confidence="2", task_outcome="complete",
                             access_barrier="none_observed", visual_evidence=evidence,
                             interaction_evidence=evidence, access_evidence=evidence)
                else:
                    r.update(missing_reason=missing_reason)
            b.write_csv(sheet, b.SHEET, rows)

    def test_smoke_pilot_and_shadow_free_clone(self):
        folder, plan = self.plan()
        self.assertEqual(len(plan["rows"]), 3)
        project = self.root / "first draft"
        project.mkdir()
        (project / "nested").mkdir()
        (project / "nested" / "blob").write_bytes(bytes(range(256)))
        summary = self.root / "neutral.txt"
        summary.write_bytes("Synthetic test data · résumé.\r\n".encode("utf-8"))
        out = self.root / "copies"
        b.fork_draft(project, summary, out)
        for arm in "AB":
            self.assertEqual(b.relative_files(project), b.relative_files(out / arm / "project"))
            self.assertEqual((out / arm / "summary.txt").read_bytes(), summary.read_bytes())
        (out/"A"/"project"/"nested"/"blob").write_bytes(b"changed")
        self.assertEqual((out/"B"/"project"/"nested"/"blob").read_bytes(), bytes(range(256)))
        with self.assertRaises(ValueError):
            b.fork_draft(project, summary, project/"copies")

    def test_formal_matrix_and_replay(self):
        a, x = self.plan("formal")
        a2, y = self.plan("formal", "replay")
        a3, z = self.plan("formal", "different", 4292)
        self.assertEqual(len(x["rows"]), 36)
        self.assertEqual(b.relative_files(a), b.relative_files(a2))
        self.assertNotEqual([r["id"] for r in x["rows"]], [r["id"] for r in z["rows"]])
        self.assertEqual(len(b.pair_ids(x)), 90)
        self.assertEqual(len({(r["task"], r["batch"], r["arm"]) for r in x["rows"]}), 36)

    def test_blind_pack_replay_and_privacy(self):
        folder, plan, rows, out = self.stage()
        repeat = self.root / "repeat"
        b.prepare_judges(folder, repeat)
        self.assertEqual(b.relative_files(out), b.relative_files(repeat))
        text_parts = []
        for f in out.rglob("*"):
            self.assertAlmostEqual(f.stat().st_mtime, 946684800, delta=1)
            text_parts.append(f.relative_to(out).as_posix().encode())
            if f.suffix == ".zip":
                with zipfile.ZipFile(f) as archive:
                    self.assertEqual(archive.comment, b"")
                    for member in archive.infolist():
                        self.assertEqual(member.date_time, (2000,1,1,0,0,0))
                        self.assertFalse(member.comment or member.extra)
                        self.assertEqual(member.external_attr, 0o100644 << 16)
                        self.assertIn(member.filename.split("/")[0], {f.stem, "views", "guide.txt", "SYNTHETIC.txt"})
                        self.assertEqual(archive.read(member), (out/member.filename).read_bytes())
            elif f.suffix == ".png":
                image = f.read_bytes()
                self.assertNotIn(b"PRIVATE", image)
                pos, tags = 8, []
                while pos < len(image):
                    size, tag = struct.unpack_from(">I4s", image, pos)
                    tags.append(tag)
                    pos += size+12
                self.assertEqual(tags, [b"IHDR", b"IDAT", b"IEND"])
            elif f.is_file():
                text_parts.append(f.read_bytes())
        all_bytes = b"\n".join(text_parts).lower()
        for marker in (b"unslop", b"codex", b"designfirst", b"private",
                       b"operator", b"receipts", b"model", b'"arm"', b"sha256", b"summary.txt"):
            self.assertNotIn(marker, all_bytes)
        if plan["config"]["designfirst"] == "0.1.0":
            self.assertNotIn(b"tEXt".lower(), all_bytes)
            self.assertNotRegex(all_bytes, rb"(?<![a-z0-9])[abc](?![a-z0-9])")
        else:
            # English prose contains the article "a" and the noun "text". The
            # PNG chunk check above still rejects tEXt, even without a payload.
            self.assertNotRegex(all_bytes, rb"(?<![a-z0-9])[bc](?![a-z0-9])")
            self.assertNotRegex(all_bytes, rb"\b(?:arm|group|condition|method)\s+['\"]?[abc]\b")
            self.assertNotRegex(all_bytes, rb'(?m)^\s*"?a"?\s*$')
        with self.assertRaises(ValueError):
            b.prepare_judges(folder, folder / "judges")
        with self.assertRaises(ValueError):
            b.clean_png(fake_png([2, 2]), [16, 12])
        with self.assertRaises(ValueError):
            b.clean_png(fake_png([2, 2])+b"postscript", [2, 2])

    def test_missing_failed_ties_traceable(self):
        folder, plan, receipts, out = self.stage({"B":"failed"})
        self.grade(out, plan, receipts, missing=("C", "01", "mobile"))
        dest = self.root / "analysis"
        result = scores.summarize(folder, out, dest)
        expected = ("合成测试数据，仅验证管道" if plan["config"]["designfirst"] == "0.1.0"
                    else "Synthetic test data for pipeline testing only.")
        self.assertEqual(result["purpose"], expected)
        self.assertFalse((dest/"summary.json").exists())
        self.assertEqual(result["comparisons"]["C-A_quality"]["equal_task_mean"], 0)
        self.assertEqual(result["comparisons"]["C-A_quality"]["tied_task_batches"], 1)
        self.assertEqual(result["comparisons"]["C-A_quality"]["matched_device_rows"], 5)
        self.assertIsNone(result["comparisons"]["C-B_quality"]["equal_task_mean"])
        self.assertEqual(result["comparisons"]["C-B_lower_quality"]["equal_task_mean"], 3)
        self.assertEqual(len(result["cost_and_delivery"]["C"]["over_budget_ids"]), 1)
        with (dest / "comparisons.csv").open(encoding="utf-8",newline="") as f:
            r = next(x for x in csv.DictReader(f) if x["metric"] == "lower_quality" and x["reference"] == "B" and x["delta"])
        self.assertEqual(float(r["candidate_value"]) - float(r["reference_value"]), float(r["delta"]))
        self.assertEqual(result["outcomes_by_arm"]["C"]["desktop"]["impression_votes"]["unsure"], 3)

    def test_infrastructure_stays_unknown(self):
        folder, plan, receipts, out = self.stage({"B":"infrastructure"})
        self.grade(out, plan, receipts)
        result = scores.summarize(folder, out, self.root / "result")
        self.assertIsNone(result["comparisons"]["C-B_lower_quality"]["equal_task_mean"])

    def test_refuse_unsupported_claims_and_stale_keys(self):
        folder, plan, receipts, out = self.stage({"B":"failed"})
        self.grade(out, plan, receipts)
        sheet = out / "01" / "scores.csv"
        rows = b.read_csv(sheet, b.SHEET)
        failed = next(r for r in rows if r["missing_reason"])
        failed["finish"] = "5"
        b.write_csv(sheet, b.SHEET, rows)
        with self.assertRaisesRegex(ValueError, "unavailable output"):
            scores.summarize(folder, out, self.root / "wrong")
        failed["finish"] = ""
        failed["id"] = "000"
        b.write_csv(sheet, b.SHEET, rows)
        with self.assertRaisesRegex(ValueError, "unknown rating"):
            scores.summarize(folder, out, self.root / "wrong")
        with self.assertRaisesRegex(ValueError, "new output"):
            b.prepare_judges(folder, out)
        receipts[1]["draft_minutes"] = "23"
        b.write_csv(folder / "receipts.csv", b.LEDGER, receipts)
        with self.assertRaisesRegex(ValueError, "A/B draft costs"):
            b.prepare_judges(folder, self.root / "wrong")

    def test_operations_require_evidence(self):
        folder, plan, receipts, out = self.stage()
        self.grade(out, plan, receipts)
        sheet = out / "01" / "scores.csv"
        rows = b.read_csv(sheet, b.SHEET)
        rows[0].update(task_outcome="unknown", missing_reason="Synthetic test data")
        b.write_csv(sheet, b.SHEET, rows)
        with self.assertRaisesRegex(ValueError, "needs a task trial"):
            scores.summarize(folder, out, self.root / "wrong")
        receipts[0]["blind_check"] = ""
        b.write_csv(folder / "receipts.csv", b.LEDGER, receipts)
        with self.assertRaisesRegex(ValueError, "blind check"):
            b.prepare_judges(folder, self.root / "wrong")

    def test_changed_assignment_and_partial_capture(self):
        folder, plan, receipts, out = self.stage()
        receipts[0]["reflow_missing"] = "Synthetic capture failure"
        b.write_csv(folder / "receipts.csv", b.LEDGER, receipts)
        report = self.root / "partial"
        with self.assertRaisesRegex(ValueError, "both capture"):
            b.prepare_judges(folder, report)
        (folder / "captures" / receipts[0]["id"] / "reflow.png").unlink()
        b.prepare_judges(folder, report)
        cards = b.read_json(report / "01" / "tasks.json")
        self.assertEqual(next(c["views"] for c in cards if c["id"] == receipts[0]["id"]), ["desktop", "mobile"])
        plan["rows"][0]["arm"] = "B"
        b.write_json(folder / "plan.json", plan)
        with self.assertRaisesRegex(ValueError, "plan assignment"):
            b.load_plan(folder)

    def test_task_weighted_and_leave_one_task_out(self):
        raw = []
        for task, batch, judge, device, a, c in [
            ("one","1","1","desktop",2,5), ("one","1","1","mobile",4,5),
            ("one","1","2","desktop",4,4), ("one","2","1","mobile",5,4),
            ("two","1","1","desktop",4,2)
        ]:
            for arm, val in [("A",a), ("C",c)]:
                raw.append(dict(task=task,batch=batch,judge=judge,device=device,arm=arm,id=arm,quality=val))
        _, result = scores.comparison(raw, "A", "quality")
        self.assertEqual(result["by_task"], {"one":0, "two":-2})
        self.assertEqual(result["equal_task_mean"], -1)
        self.assertEqual(result["leave_one_task_out"], {"one":-2, "two":0})


# With the original release supplied, run the same nine cases on its actual
# inputs as well. Always test current studies standalone and offline.
if os.environ.get("DESIGNFIRST_V010_SOURCE"):
    class LegacyBenchmark(Benchmark):
        protocol = Path(os.environ["DESIGNFIRST_V010_SOURCE"]) / "evaluation/protocol.json"


class EnglishRelease(unittest.TestCase):
    def test_task_data_and_worked_endpoints(self):
        source = b.FIXTURES
        copy = b.read_json(source / "reader/copy.json")
        self.assertEqual(copy["date"], "2046-09-18")
        self.assertIn("TIDELOG2046NORTHCHANNEL", copy["headline"])
        self.assertEqual(len(copy["sections"]), 3)
        title, paragraph = copy["sections"][-1]
        self.assertEqual(title, "Return trip")
        self.assertIn("1.72", paragraph)
        items = b.read_json(source / "queue/jobs.json")
        self.assertEqual([item["id"] for item in items], ["R-14", "R-19", "R-21"])
        self.assertEqual(len({item["state"] for item in items}), 1)
        readings = b.read_csv(source / "gauges/gauges.csv", ["reach", "station", "day1_m", "day2_m"])
        self.assertEqual([(r["day1_m"], r["day2_m"]) for r in readings], [
            ("1.45", "1.13"), ("0.80", "0.66"), ("", "0.59"),
            ("1.73", "1.78"), ("0.00", "0.06"), ("1.24", "")])
        drops = [(Decimal(r["day1_m"]) - Decimal(r["day2_m"]), r["station"]) for r in readings
                 if r["reach"] == "West" and r["day1_m"] and r["day2_m"]]
        self.assertEqual(max(drops), (Decimal("0.32"), "Stone Bridge"))

    def test_legacy_inputs_are_optional_and_version_bound(self):
        current = b.read_json(b.HERE / "protocol.json")
        with patch.dict(os.environ, {"DESIGNFIRST_V010_SOURCE": ""}):
            self.assertEqual(b.lock_inputs(current), b.read_json(b.HERE / "fixture_hashes.json"))
            with self.assertRaisesRegex(ValueError, "DESIGNFIRST_V010_SOURCE"):
                b.lock_inputs(current | {"designfirst": "0.1.0"})
        with patch.dict(os.environ, {"DESIGNFIRST_V010_SOURCE": str(b.HERE.parent)}):
            with self.assertRaisesRegex(ValueError, "archive mismatch"):
                b.lock_inputs(current | {"designfirst": "0.1.0"})
        with self.assertRaisesRegex(ValueError, "version"):
            b.lock_inputs(current | {"designfirst": "0.1.2"})
        with self.assertRaisesRegex(ValueError, "English study corpus"):
            b.lock_inputs(current | {"locale": "unknown"})

    def test_english_blind_cards_use_the_locked_briefs(self):
        config = b.read_json(b.HERE / "protocol.json")
        config.update(batches=1, judges=["01"])
        with tempfile.TemporaryDirectory() as temp:
            folder, observers = Path(temp) / "key", Path(temp) / "judges"
            data = b.plan_batch(config, "formal", 1042, folder, synthetic=True)
            rows = b.read_csv(folder / "receipts.csv", b.LEDGER)
            for row in rows:
                row.update(status="infrastructure", reason="synthetic", draft_minutes="0", revision_minutes="0")
            b.write_csv(folder / "receipts.csv", b.LEDGER, rows)
            b.prepare_judges(folder, observers)
            cards = b.read_json(observers / "01/tasks.json")
            self.assertEqual(len(cards), 12)
            by_id = {r["id"]: r["task"] for r in data["rows"]}
            for card in cards:
                source = b.FIXTURES / by_id[card["id"]]
                brief = b.read_json(source / "brief.json")
                self.assertEqual(set(brief["states"]), set(b.VIEWS))
                for field in ("title", "endpoint", "states", "boundary"):
                    self.assertEqual(card[field], brief[field])
                for path in brief["assets"]:
                    self.assertTrue((source / path).is_file())
                    self.assertNotIn(path, json.dumps(card, ensure_ascii=False))
                self.assertNotEqual(card["brief"], brief["brief"])
            self.assertEqual((observers / "guide.txt").read_bytes(), (b.HERE / "judge-guide.txt").read_bytes())
            self.assertIn("Synthetic test data", (observers / "SYNTHETIC.txt").read_text("utf-8"))
            data["fixture_hashes"]["reader/copy.json"] = "0" * 64
            b.write_json(folder / "plan.json", data)
            with self.assertRaisesRegex(ValueError, "asset lock"):
                b.load_plan(folder)


if __name__ == "__main__":
    unittest.main(verbosity=2)
