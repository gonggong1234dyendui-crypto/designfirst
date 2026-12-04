"""Offline record-logic fixtures. No screenshots, choices, or reviews here are live observations."""

import base64
from contextlib import redirect_stdout
import copy
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TESTS = Path(__file__).resolve().parent
SCRIPT = TESTS.parent / "skills" / "designfirst" / "scripts" / "records.py"
spec = importlib.util.spec_from_file_location("designfirst_records", SCRIPT)
records = importlib.util.module_from_spec(spec)
spec.loader.exec_module(records)

# An inline one-pixel test image for attachment format and digest checks.
PIXEL = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/lHEAAAAASUVORK5CYII=")


class RecordTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="record-fixture-", dir=TESTS)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.image = self.root / "logic-fixture.png"
        self.image.write_bytes(PIXEL)
        self.option_a = self.root / "inline.html"
        self.option_b = self.root / "summary.html"
        self.option_a.write_text("<main>Sample log beside each station</main>", encoding="utf-8")
        self.option_b.write_text("<main>Sample station index above the log</main>", encoding="utf-8")

    def cli(self, *args, code=0):
        output = io.StringIO()
        with redirect_stdout(output):
            status = records.main(list(map(str, args)))
        result = json.loads(output.getvalue())
        self.assertEqual(status, code, result)
        return result

    def start(self, name="first", mode="full"):
        run = self.root / name
        self.cli("init", run, "--mode", mode)
        path = run / "record.json"
        return path, json.loads(path.read_text(encoding="utf-8"))

    def save(self, path, record):
        path.write_text(json.dumps(record), encoding="utf-8")

    def make_check(self, shot, stage="implementation", width=320):
        return {
            "stage": stage, "state": "entry focused", "viewport": [width, 844],
            "visual": {"status": "reviewed", "outcome": "pass", "screenshot": shot,
                       "observer": "synthetic reviewer", "observation": "fixture label fits"},
            "behavior": {"action": "Tab to entry", "method": "keyboard", "outcome": "pass",
                         "detail": "fixture focus reaches entry"}
        }

    def full(self, name="first"):
        path, r = self.start(name)
        shot = self.cli("attach", path, self.image)
        r["environment"] = "synthetic record fixture"
        r["brief"] = {"content": "sample station notices", "task": "find a notice", "edge": "long names"}
        r["question"] = "Can readers keep a station paired with its notice?"
        r["reject_if"] = "A notice loses the station name on wrap."
        r["directions"] = [
            {"id": "A", "difference": "notice beside each station",
             "prototype": self.cli("attach", path, self.option_a)},
            {"id": "B", "difference": "station index above notices",
             "prototype": self.cli("attach", path, self.option_b)}
        ]
        r["decision"] = {"via": "reply", "asked": True, "response": "B", "signal": "user selected B",
                         "recommended": "A", "reason": "short walk to entries", "selected": "B"}
        r["trial"] = {"changed": "one longer station name", "conclusion": "station starts its own line"}
        r["handoff"] = {"order": "station then notice", "states": "focus and empty",
                        "responsive": "index stacks", "preserve": "keep name with entry",
                        "flexible": "gutter", "acceptance": "find and focus entry", "open": []}
        r["checks"] = [self.make_check(shot, "prototype"), self.make_check(shot)]
        for entry in r["checks"]:
            entry["direction"] = "B"
        r["review"] = {"context": "self", "note": "fixture's author checked the same record"}
        self.save(path, r)
        return path, r

    def compact(self):
        path, r = self.start(mode="compact")
        shot = self.cli("attach", path, self.image)
        r.update(environment="synthetic record fixture", reproduction="320px; long entry clips focus",
                 change="allow this local label to wrap",
                 checks=[self.make_check(shot), self.make_check(shot, width=360)],
                 review={"context": "self", "note": "fixture author's own check"})
        self.save(path, r)
        return path, r

    def check(self, path, record, code=0, *extra):
        self.save(path, record)
        return self.cli("check", path, *extra, code=code)

    def test_full_offer_and_select_b_over_recommendation(self):
        path, _ = self.full()
        result = self.cli("check", path)
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["stage"], "delivery")

    def test_skip_selects_recommended_b_only_on_explicit_signal(self):
        path, r = self.full()
        d = r["decision"]
        d.update(via="skip", signal="skip, you decide", response="skip", recommended="B")
        self.assertEqual(self.check(path, r)["status"], "pass")
        d["response"] = None
        self.check(path, r, 1)
        d.update(response="skip", selected="A")
        self.check(path, r, 1)

    def test_pre_authorized_unattended_and_unasked_designer(self):
        path, r = self.full()
        for via, signal in [("authorized", "brief gives automatic choice"), ("unattended", "batch entry"),
                            ("designer", "no question sent; chosen by the designer")]:
            with self.subTest(via=via):
                r["decision"].update(via=via, asked=False, response=None, signal=signal, recommended="B")
                self.assertEqual(self.check(path, r)["status"], "pass")
                r["decision"]["asked"] = True
                self.check(path, r, 1)

    def test_pending_reply_and_mismatched_selection(self):
        path, r = self.full()
        for via, response in [("waiting", None), ("reply", None), ("reply", "A"), ("skip", None)]:
            with self.subTest(via=via, response=response):
                r["decision"].update(via=via, response=response)
                self.check(path, r, 1)

    def test_fixed_slice_and_custom_direction(self):
        path, r = self.full()
        r["directions"] = [r["directions"][1]]
        r["decision"].update(via="fixed", asked=False, response=None, recommended="B",
                             signal="existing index contract", reason="preserve navigation contract")
        self.assertEqual(self.check(path, r)["status"], "pass")
        r["decision"].update(via="custom", asked=True, response="B")
        self.check(path, r, 1)
        r["directions"].append({"id": "custom", "difference": "requested collapsed index",
                                "prototype": self.cli("attach", path, self.option_a, "--name", "custom.html")})
        r["decision"].update(response="custom", selected="custom", signal="user requested collapsed index")
        for entry in r["checks"]:
            entry["direction"] = "custom"
        self.assertEqual(self.check(path, r)["status"], "pass")

    def test_handoff_precedes_implementation_and_delivery_requires_both(self):
        path, r = self.full()
        implementation = r["checks"].pop()
        self.assertEqual(self.check(path, r, 0, "--stage", "handoff")["stage"], "handoff")
        self.check(path, r, 1)
        r["checks"].append(implementation)
        r["handoff"]["acceptance"] = ""
        self.check(path, r, 1)

    def test_implementation_must_refer_to_selected_prototype(self):
        path, r = self.full()
        for index in (0, 1):
            with self.subTest(index=index):
                attempt = copy.deepcopy(r)
                attempt["checks"][index]["direction"] = "A"
                self.check(path, attempt, 1)

    def test_compact_reproduction_and_adjacent_width(self):
        path, r = self.compact()
        self.assertEqual(self.cli("check", path)["mode"], "compact")
        self.cli("check", path, "--stage", "handoff", code=1)
        r["checks"][1] = r["checks"][0]
        self.check(path, r, 1)

    def test_captured_unreviewed_and_missing_browser(self):
        path, r = self.compact()
        primary, neighbor = r["checks"]
        shot = primary["visual"]["screenshot"]
        primary["visual"] = {"status": "captured", "screenshot": shot, "outcome": "unknown",
                             "reason": "no image input", "manual": "open the attached capture"}
        neighbor["visual"] = {"status": "unavailable", "outcome": "unknown",
                              "reason": "no browser", "manual": "open fixture at 360px"}
        neighbor["behavior"] = {"action": "focus the label", "method": "static", "outcome": "unknown",
                                "detail": "source contains a button; press Tab in a browser to verify"}
        report = self.check(path, r)
        self.assertEqual(report["status"], "degraded")
        self.assertEqual(len(report["limitations"]), 3)
        primary["visual"]["outcome"] = "pass"
        self.check(path, r, 1)
        primary["visual"]["outcome"] = "unknown"
        neighbor["behavior"]["outcome"] = "pass"
        self.check(path, r, 1)

    def test_open_issues_are_reported_after_implementation(self):
        path, r = self.full()
        r["checks"][0]["visual"]["outcome"] = "issue"
        self.assertEqual(self.check(path, r)["status"], "pass")
        r["checks"][1]["behavior"].update(outcome="issue", detail="Tab skips entry")
        report = self.check(path, r, 2)
        self.assertIn("Tab skips entry", report["issues"][0])

    def test_review_context_and_minimal_inputs(self):
        path, r = self.compact()
        for context in ["self", "inherited-agent", "human"]:
            r["review"].update(context=context, note="review performed in recorded context")
            self.assertEqual(self.check(path, r)["review"], context)
        r["review"].update(context="none", note="no review context available")
        self.assertEqual(self.check(path, r)["status"], "degraded")
        r["review"] = {"context": "fresh-agent", "history": "separate", "inputs": ["brief", "screenshots"],
                       "note": "judge received just brief and captures"}
        self.assertEqual(self.check(path, r)["review"], "fresh-agent")
        r["review"]["inputs"].append("design decisions")
        self.check(path, r, 1)
        r["review"].update(inputs=["brief"], history="inherited")
        self.check(path, r, 1)

    def test_archive_missing_changed_fake_image_and_absolute_path(self):
        path, r = self.full()
        prototype = r["directions"][0]["prototype"]
        original = (path.parent / prototype["path"])
        original.write_text("different content", encoding="utf-8")
        self.check(path, r, 1)
        original.unlink()
        self.check(path, r, 1)
        prototype.update(self.cli("attach", path, self.option_a))
        r["checks"][0]["visual"]["screenshot"] = prototype
        self.check(path, r, 1)
        for invalid in ("../other.html", "/a.html", "files/../old.html", "files/C:old", "files/NUL.txt"):
            with self.subTest(path=invalid):
                bad = copy.deepcopy(r)
                bad["directions"][0]["prototype"]["path"] = invalid
                result = self.check(path, bad, 1)
                self.assertNotIn("raster", result["reason"])

    def test_retry_does_not_replace_chosen_assets_or_selected_direction(self):
        path, _ = self.full()
        before = path.read_bytes()
        dest = path.parent / "files" / self.option_b.name
        snapshot = dest.read_bytes()
        self.cli("init", path.parent, "--mode", "full", code=1)
        self.cli("attach", path, self.option_a, "--name", self.option_b.name, code=1)
        self.assertEqual(before, path.read_bytes())
        self.assertEqual(snapshot, dest.read_bytes())
        self.cli("check", path)

    def test_neighboring_runs_reject_stale_reference_even_with_same_bytes(self):
        first, first_record = self.full()
        second, second_record = self.full("second")
        stale = first_record["checks"][0]["visual"]["screenshot"]
        self.assertEqual(stale["sha256"], second_record["checks"][0]["visual"]["screenshot"]["sha256"])
        second_record["checks"][0]["visual"]["screenshot"] = stale
        self.assertIn("different run", self.check(second, second_record, 1)["reason"])
        self.assertIn("does not belong", self.check(second, first_record, 1)["reason"])
        self.assertEqual(self.cli("check", first)["status"], "pass")

    def test_blank_template_malformed_duplicate_keys_and_wrong_types(self):
        path, original = self.start()
        self.cli("check", path, code=1)
        for invalid in ("{", "[]", '{"run_id":"one","run_id":"two"}'):
            path.write_text(invalid, encoding="utf-8")
            self.cli("check", path, code=1)
        original["schema"] = True
        self.check(path, original, 1)
        self.cli("attach", path, self.root / "absent.html", code=1)

    def test_installed_script_entry_returns_real_exit_codes(self):
        path, r = self.compact()
        command = [sys.executable, "-B", str(SCRIPT), "check", str(path)]
        passed = subprocess.run(command, cwd=self.root, capture_output=True, check=False)
        self.assertEqual(passed.returncode, 0, passed.stderr)
        self.assertEqual(json.loads(passed.stdout)["status"], "pass")
        del r["checks"][1]["visual"]["screenshot"]
        self.save(path, r)
        refused = subprocess.run(command, cwd=self.root, capture_output=True, check=False)
        self.assertEqual(refused.returncode, 1, refused.stderr)
        self.assertEqual(json.loads(refused.stdout)["status"], "invalid")


if __name__ == "__main__":
    unittest.main()
