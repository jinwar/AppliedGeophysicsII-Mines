"""Refresh only instructor materials. Run with Python 3.9+ from any directory."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parent
BASE = "https://jinwar.github.io/AppliedGeophysicsII-Mines/downloads/"
ARCHIVE = "AppliedGeophysicsII.zip"
MATERIALS = "Course_Materials"
PREFIX = "AppliedGeophysicsII/" + MATERIALS + "/"
MANIFEST = "course-version.json"
LIMIT = 256 * 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def download(name, limit):
    with urlopen(BASE + name, timeout=45) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Download exceeds the course size limit.")
    return data


def check_local(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("Expected an ordinary Course_Materials folder.")
    for path in folder.rglob("*"):
        if path.is_symlink() or getattr(path.lstat(), "st_file_attributes", 0) & 1024:
            raise ValueError(f"Linked path in course materials: {path.name}")
    record = json.loads((folder / MANIFEST).read_text(encoding="utf-8"))
    files = record["files"]
    if not isinstance(files, dict) or not files:
        raise ValueError("Missing course file list.")
    for path in folder.rglob("*"):
        if path.is_dir():
            continue
        rel = path.relative_to(folder).as_posix()
        if rel == MANIFEST or path.name in {".DS_Store", "Thumbs.db", "desktop.ini"}:
            continue
        if not path.is_file() or digest(path.read_bytes()) != files.get(rel):
            raise ValueError(f"Local change in {rel}. Save your work separately and follow "
                             "the manual update steps in Getting Started.")
    return record


def unpack(archive, stage):
    total = 0
    seen = set()
    with ZipFile(archive) as source:
        for item in source.infolist():
            if not item.filename.startswith(PREFIX) or item.is_dir():
                continue
            rel = item.filename[len(PREFIX):]
            parts = rel.split("/")
            if (any(not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", part)
                    or part.endswith(".") for part in parts)
                    or stat.S_ISLNK(item.external_attr >> 16) or rel.lower() in seen):
                raise ValueError("Unexpected path in the course archive.")
            total += item.file_size
            if total > LIMIT:
                raise ValueError("Unpacked course is too large.")
            seen.add(rel.lower())
            path = stage.joinpath(*parts)
            path.parent.mkdir(parents=True, exist_ok=True)
            with source.open(item) as src, path.open("xb") as dst:
                shutil.copyfileobj(src, dst)
    record = check_local(stage)
    if seen != {p.lower() for p in record["files"]} | {MANIFEST}:
        raise ValueError("Incomplete course download.")
    return record


def update(root, fetch=download):
    folder = root / MATERIALS
    current = check_local(folder)
    remote = json.loads(fetch("version.json", 8192))
    if (remote["version"] == current["version"]
            and all((folder / p).is_file() for p in current["files"])):
        print("Course materials are current.", current["version"])
        return
    print(f"Downloading {len(remote['lectures'])} lecture sections and course materials "
          f"({remote['bytes'] / 1_000_000:.1f} MB)...")
    data = fetch(ARCHIVE, LIMIT)
    if digest(data) != remote["sha256"]:
        raise ValueError("Download does not match the published version. Retry later.")
    backup = root / "Course_Materials.previous"
    if os.path.lexists(backup):
        raise ValueError("Move Course_Materials.previous to a safe location first.")
    with tempfile.TemporaryDirectory(dir=root) as temp:
        archive = Path(temp) / ARCHIVE
        archive.write_bytes(data)
        stage = Path(temp) / "new"
        stage.mkdir()
        record = unpack(archive, stage)
        if record["version"] != remote["version"]:
            raise ValueError("The downloaded edition differs from the listed edition.")
        check_local(folder)
        folder.rename(backup)
        try:
            stage.rename(folder)
        except BaseException:
            backup.rename(folder)
            raise
        shutil.rmtree(backup)
    print("Updated Course_Materials to", record["version"])
    print("Open Course_Materials/Course_Index.md to see the available lectures.")


if __name__ == "__main__":
    try:
        update(ROOT)
    except (OSError, ValueError, TypeError, KeyError, BadZipFile, RuntimeError) as error:
        sys.exit(f"Update stopped: {error}\nKeep your existing folder. See Getting Started "
                 "for manual update instructions.")
