"""Regression checks for project-scoped discovery and the English-only distribution."""
import html
from html.parser import HTMLParser
from pathlib import Path
import posixpath
import re
import sys
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import release
from host_probe import identifies_example


def public_paths():
    extra = (ROOT / "tools/source-files.txt").read_text(encoding="utf-8").splitlines()
    return {ROOT / name for name in extra} | {release.SOURCE / name for name in release.SKILL_FILES}


class Resources(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for field, value in attrs:
            if field in {"src", "href"} and value:
                self.links.append(value)


class LanguageTests(unittest.TestCase):
    def test_one_entry_with_four_relevant_reference_targets(self):
        files = release.skill_sources()
        entry = files["SKILL.md"].decode()
        markdown = {name for name in files if name.endswith(".md")}
        linked = re.findall(r"\]\((references/[^)]*)\)", entry)
        expected = {"references/" + name + ".md" for name in ("evidence", "examples", "prototypes", "records")}
        self.assertCountEqual(linked, expected)
        self.assertEqual(markdown, expected | {"SKILL.md"})

    def test_only_one_official_document_and_corpus_per_path(self):
        paths = {p.relative_to(ROOT).as_posix() for p in public_paths()}
        self.assertFalse(any(".zh-CN." in p or p.startswith("evaluation/fixtures-en/") for p in paths))
        self.assertIn("evaluation/fixtures/reserve/snapshot/index.html", paths)
        self.assertIn("evaluation/fixture_hashes.json", paths)

    def test_relative_document_and_page_links_in_source_package(self):
        public = public_paths()
        names = {path.relative_to(ROOT).as_posix() for path in public}
        for path in sorted(public):
            ext = path.suffix.lower()
            if ext not in {".md", ".html"}:
                continue
            body = path.read_text(encoding="utf-8")
            if ext == ".md":
                links = re.findall(r"\[[^\]\n]*\]\(([^)\n]+)\)", body)
            else:
                parser = Resources()
                parser.feed(body)
                links = parser.links
            for dest in links:
                parsed = urlsplit(html.unescape(dest.strip("<>")))
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue
                name = posixpath.normpath(posixpath.join(path.parent.relative_to(ROOT).as_posix(), unquote(parsed.path)))
                with self.subTest(path=path.relative_to(ROOT), dest=dest):
                    self.assertIn(name, names)
                    self.assertTrue((ROOT / name).is_file())

    def test_probe_examples_in_both_languages(self):
        self.assertTrue(identifies_example("Which scheduled departure serves the transfer stop?", "en"))
        self.assertTrue(identifies_example("换乘站属于哪一班车", "zh-CN"))
        self.assertFalse(identifies_example("The connection is busy.", "en"))
        for lang in ("en", "zh-CN"):
            self.assertFalse(identifies_example("Tab / Enter", lang))

if __name__ == "__main__":
    unittest.main()
