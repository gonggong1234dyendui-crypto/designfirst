"""Build and check this project's deterministic local distribution (standard library)."""
import argparse
import hashlib
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import sys
from tempfile import NamedTemporaryFile
from zipfile import BadZipFile, ZIP_STORED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "skills" / "designfirst"
VERSION = "0.1.1"
SKILL_FILES = (
    "LICENSE",
    "SKILL.md",
    "assets/record-compact.json",
    "assets/record-full.json",
    "references/evidence.md",
    "references/examples.md",
    "references/prototypes.md",
    "references/records.md",
    "scripts/records.py",
)
PREFIX = "designfirst/"


def ensure(condition, detail):
    if not condition:
        raise ValueError(detail)


def read_public_file(directory, name):
    relative = PurePosixPath(name)
    ensure(relative.as_posix() == name and not relative.is_absolute()
           and not set(relative.parts) & {"..", "."} and ":" not in name and "\\" not in name,
           f"invalid manifest path: {name}")
    path = directory.joinpath(*relative.parts)
    ensure(path.resolve() == directory.resolve().joinpath(*relative.parts),
           f"linked file or directory: {name}")
    return path.read_bytes()


def check_contents(files):
    ensure(set(files) == set(SKILL_FILES), "unexpected or missing skill files")
    decoded = {name: data.decode("utf-8") for name, data in files.items()}
    header = decoded["SKILL.md"].splitlines()
    # A deliberately narrow contract for this release, not a YAML implementation.
    ensure(len(header) > 6 and header[:2] == ["---", "name: designfirst"]
           and header[2].startswith("description: ")
           and 1 <= len(header[2][13:].strip()) <= 1024
           and header[3:6] == ["metadata:", f'  version: "{VERSION}"', "---"],
           f"expected the designfirst {VERSION} front matter")
    description = header[2][13:]
    ensure(": " not in description and " #" not in description
           and description[0] not in "!&*{[|>'\"%@`#", "expected a plain description")
    for name, body in decoded.items():
        if not name.endswith(".md"):
            continue
        for dest in re.findall(r"\[[^\]\n]*\]\(([^)\n]+)\)", body):
            if dest.startswith(("https://", "#")):
                continue
            target = dest.split("#", 1)[0]
            # Resolve documented ../ links inside the distribution.
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(name), target))
            ensure(resolved in files, f"{name}: missing local reference {dest}")


def skill_sources():
    files = {name: read_public_file(SOURCE, name) for name in SKILL_FILES}
    ensure(files["LICENSE"] == read_public_file(ROOT, "LICENSE"), "repository and skill licenses differ")
    check_contents(files)
    return files


def write_archive(destination, files):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=destination.parent, delete=False) as temp:
        temp_path = Path(temp.name)
    try:
        with ZipFile(temp_path, "w", compression=ZIP_STORED) as archive:
            for name, data in sorted(files.items()):
                info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data)
        os.replace(temp_path, destination)
    finally:
        temp_path.unlink(missing_ok=True)
    print(f"{hashlib.sha256(destination.read_bytes()).hexdigest()}  {destination.name}")


def verify_archive(path):
    with ZipFile(path) as archive:
        entries = archive.infolist()
        ensure(len(entries) == len(SKILL_FILES) and
               {e.filename for e in entries} == {PREFIX + name for name in SKILL_FILES},
               "archive layout differs from release manifest")
        for entry in entries:
            ensure(entry.file_size < 2_000_000 and entry.external_attr >> 16 == 0o100644,
                   f"unexpected size or file mode: {entry.filename}")
        check_contents({name: archive.read(PREFIX + name) for name in SKILL_FILES})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("pack", "source"):
        sub = actions.add_parser(action)
        suffix = "-source" if action == "source" else ""
        sub.add_argument("--out", type=Path, default=ROOT / "dist" / f"designfirst-{VERSION}{suffix}.zip")
    actions.add_parser("verify").add_argument("zip", type=Path)
    args = parser.parse_args()
    if args.action == "verify":
        verify_archive(args.zip)
        print(f"Verified {len(SKILL_FILES)} files, relative links and release header.")
        return
    skill = skill_sources()
    if args.action == "pack":
        write_archive(args.out, {PREFIX + k: v for k, v in skill.items()})
        verify_archive(args.out)
    else:
        manifest = (ROOT / "tools" / "source-files.txt").read_text(encoding="utf-8").splitlines()
        files = {f"DesignFirst/skills/designfirst/{k}": v for k, v in skill.items()}
        for name in manifest:
            key = f"DesignFirst/{name}"
            ensure(key not in files, f"duplicate source entry: {name}")
            files[key] = read_public_file(ROOT, name)
        write_archive(args.out, files)


if __name__ == "__main__":
    try:
        main()
    except (OSError, BadZipFile, ValueError) as exc:
        print(f"Release check failed: {exc}", file=sys.stderr)
        sys.exit(1)
