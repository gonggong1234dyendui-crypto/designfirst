import hashlib
import importlib.util
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("release", ROOT / "tools" / "release.py")
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class ReleaseTests(unittest.TestCase):
    def test_install_and_execute_from_archive(self):
        with TemporaryDirectory() as temp:
            base = Path(temp)
            bundle = base / "skill.zip"
            tool = [sys.executable, "-I", "-B", str(ROOT / "tools" / "release.py")]
            subprocess.run([*tool, "pack", "--out", str(bundle)], check=True, capture_output=True)
            subprocess.run([*tool, "verify", str(bundle)], check=True, capture_output=True)
            project = base / "project with spaces"
            with ZipFile(bundle) as archive:
                archive.extractall(project / ".agents" / "skills")
            installed = project / ".agents" / "skills" / "designfirst"
            release.check_contents({p.relative_to(installed).as_posix(): p.read_bytes()
                                    for p in installed.rglob("*") if p.is_file()})
            for name in release.SKILL_FILES:
                self.assertEqual((installed / name).read_bytes(), (release.SOURCE / name).read_bytes())
            runner = [sys.executable, "-I", "-B", str(installed / "scripts" / "records.py")]
            run = project / ".designfirst" / "runs" / "sample"
            subprocess.run([*runner, "init", str(run), "--mode", "compact"], check=True, capture_output=True)
            rejected = subprocess.run([*runner, "check", str(run / "record.json")], capture_output=True)
            self.assertNotEqual(rejected.returncode, 0, "empty template cannot pass")
            original = hashlib.sha256(bundle.read_bytes()).digest()
            subprocess.run([*tool, "pack", "--out", str(bundle)], check=True, capture_output=True)
            self.assertEqual(original, hashlib.sha256(bundle.read_bytes()).digest())

    def test_version_and_reference_must_match(self):
        files = release.skill_sources()
        version = release.VERSION.encode("ascii")
        altered = files["SKILL.md"].replace(b'"' + version + b'"', version)
        with self.assertRaisesRegex(ValueError, "front matter"):
            release.check_contents({**files, "SKILL.md": altered})
        with self.assertRaisesRegex(ValueError, "missing local reference"):
            release.check_contents({**files, "SKILL.md": files["SKILL.md"] + b"\n[example](references/absent.md)\n"})

    def test_unlisted_zip_member_rejected(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "extra.zip"
            entries = {release.PREFIX + k: v for k, v in release.skill_sources().items()}
            release.write_archive(path, {**entries, "designfirst/local-cache.txt": b"unpublished"})
            with self.assertRaisesRegex(ValueError, "layout"):
                release.verify_archive(path)


if __name__ == "__main__":
    unittest.main()
