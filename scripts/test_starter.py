"""Test the exact downloadable archive using an offline copy of its update endpoint."""
import hashlib
from io import BytesIO
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def check(downloads):
    blob = (downloads / "AppliedGeophysicsII.zip").read_bytes()
    meta = (downloads / "version.json").read_bytes()
    release = json.loads(meta)
    assert hashlib.sha256(blob).hexdigest() == release["sha256"]
    starter = (downloads / "AppliedGeophysicsII-Starter.zip").read_bytes()
    assert len(starter) < 25_000, "Keep the initial student download small"
    with TemporaryDirectory() as temp:
        root = Path(temp) / "AppliedGeophysicsII"
        with ZipFile(BytesIO(starter)) as z:
            assert all(name.startswith("AppliedGeophysicsII/") and ".." not in Path(name).parts
                       for name in z.namelist())
            assert not any("/Lecture_Notes/" in p or "/assets/" in p for p in z.namelist())
            z.extractall(temp)
        course = root / "Course_Materials"
        assert "update_course.py" in (course / "Course_Index.md").read_text(encoding="utf-8")
        assert not (course / "Lecture_Notes").exists()
        for name in ["AI_Tutor_Instructions.md", "Lab_Report_Template.md",
                     "Submission_Guidelines.md", "Lab_Instructions/Lab01/Setup.md"]:
            assert (course / name).is_file()
        for name in ["AGENTS.md", "CLAUDE.md", "Student_Learning_Record.md", "README.md"]:
            assert (root / name).is_file()
        update = runpy.run_path(str(root / "update_course.py"))["update"]
        calls = []

        def fetch(name, limit):
            calls.append(name)
            assert name in ("version.json", "AppliedGeophysicsII.zip")
            return meta if name == "version.json" else blob

        personal = ["My_Labs/Lab01/code/my_lab.py", "My_Labs/Lab01/chat_history/chat.md",
                    "Exam_Preparation/practice.md", "Student_Learning_Record.md", "AGENTS.md"]
        for name in personal:
            (root / name).write_bytes(b"personal work")
        # A first run after students have already started a lab must keep their work.
        update(root, fetch)
        assert calls == ["version.json", "AppliedGeophysicsII.zip"]
        assert all((root / p).read_bytes() == b"personal work" for p in personal)
        index = (course / "Course_Index.md").read_text(encoding="utf-8")
        for slug in release["lectures"]:
            name = f"Lecture_Notes/{slug}/notes.qmd"
            assert name in index and (course / name).is_file()
        lab = course / "Lecture_Notes" / "week1-lab"
        assert (lab / "signal-sum.html").is_file()
        assert "signal-sum.html" in (lab / "notes.qmd").read_text(encoding="utf-8")
        calls.clear()
        update(root, fetch)
        assert calls == ["version.json"]
        manifest = course / "course-version.json"
        old = json.loads(manifest.read_bytes())
        old["version"] = "older-edition"
        manifest.write_text(json.dumps(old), encoding="utf-8")
        (course / "my-notes.md").write_bytes(b"student notes")
        try:
            update(root, fetch)
        except ValueError as error:
            assert "Local change" in str(error)
        else:
            raise AssertionError("Unexpected overwrite")
        assert (course / "my-notes.md").read_bytes() == b"student notes"
        (course / "my-notes.md").unlink()
        try:
            update(root, lambda name, limit: meta if name.endswith(".json") else b"bad zip")
        except ValueError as error:
            assert "Download does not match" in str(error)
        else:
            raise AssertionError("Corrupt download accepted")
        assert json.loads(manifest.read_bytes()) == old
        (course / "Course_Index.md").unlink()
        update(root, fetch)
        assert (course / "Course_Index.md").read_text(encoding="utf-8") == index
        assert json.loads(manifest.read_bytes())["version"] == release["version"]
        assert all((root / p).read_bytes() == b"personal work" for p in personal)
        assert not (root / "Course_Materials.previous").exists()
        print("Lightweight setup, first download, repeat updates and student file preservation passed.")


if __name__ == "__main__":
    import sys
    check(Path(sys.argv[1] if len(sys.argv) > 1 else "downloads"))
