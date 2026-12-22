"""Build a small setup ZIP and a separate full download for the course updater."""
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "AppliedGeophysicsII"
SITE = "https://jinwar.github.io/AppliedGeophysicsII-Mines/"
STATIC = ("AGENTS.md", "CLAUDE.md", "README.md", "Student_Learning_Record.md", "update_course.py")
GUIDES = ("AI_Tutor_Instructions.md", "Lab_Report_Template.md", "Submission_Guidelines.md")
EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".avif"}
PRIVATE = re.compile(rb"notion(?:-file-block)?://|(?:^|[/\.])notion\.(?:so|site|com)\b", re.I)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_package(starter, archive, materials):
    files = dict(materials)
    hashes = {p: digest(data) for p, data in sorted(files.items())}
    version = digest(json.dumps(hashes, sort_keys=True).encode())[:16]
    files["course-version.json"] = json.dumps(
        {"version": version, "files": hashes}, indent=2).encode()

    payload = {"Course_Materials/" + name: data for name, data in files.items()}
    for name in STATIC:
        payload[name] = (starter / name).read_bytes()
    for sub in ("code", "figures", "data", "report", "chat_history"):
        payload[f"My_Labs/Lab01/{sub}/"] = b""
    payload["Exam_Preparation/"] = b""

    with ZipFile(archive, "w") as package:
        for name, data in sorted(payload.items()):
            if PRIVATE.search(data):
                raise ValueError(f"Private link in {name}")
            info = ZipInfo(PACKAGE + "/" + name)
            info.create_system = 3
            info.external_attr = ((0o40755 << 16) | 16) if name.endswith("/") else 0o100644 << 16
            package.writestr(info, data, compress_type=ZIP_DEFLATED)
    return version


def build(root=ROOT):
    starter = root / "student-starter"
    guides = starter / "Course_Materials"
    output = root / "downloads"
    output.mkdir(exist_ok=True)
    files = {name: (guides / name).read_bytes() for name in GUIDES}
    labs = sorted(guides.glob("Lab_Instructions/Lab*/*.md"))
    for path in labs:
        files[path.relative_to(guides).as_posix()] = path.read_bytes()

    contents = (root / "index.qmd").read_text(encoding="utf-8")
    sections = list(dict.fromkeys(re.findall(r"\(([a-z0-9_-]+)/notes\.qmd\)", contents)))
    if not sections:
        raise ValueError("No published lectures found on the home page")
    prefix = "Lecture_Notes/"
    files[prefix + "index.qmd"] = contents.replace(
        "(getting-started.qmd)", "(" + SITE + "getting-started.html)").encode()
    files[prefix + "shared/experiments.js"] = (root / "shared/experiments.js").read_bytes()
    index = ["# Applied Geophysics II · Course index", "",
             "Use the local notes for tutoring and the web pages for interactive experiments. "
             "Open only the relevant lecture and its figures. Use the section names below to locate a topic.",
             "", "[Course website](" + SITE + ") · [Getting Started](" + SITE + "getting-started.html)"]
    for section in sections:
        folder = root / section
        notes = (folder / "notes.qmd").read_text(encoding="utf-8")
        title = re.search(r'^title:\s*(.+)$', notes, re.M).group(1).strip('"\'')
        target = prefix + section + "/"
        files[target + "notes.qmd"] = notes.encode()
        index.extend(["", "## " + title, "", f"[Local notes]({target}notes.qmd) · "
                      f"[Read online]({SITE}{section}/notes.html)", ""])
        for heading in re.findall(r"^## ([^\n]+)", notes, re.M):
            index.append("- " + re.sub(r" \{#[^}]+\}$", "", heading))
        if section == "week1-lab":
            files[target + "signal-sum.html"] = (folder / "signal-sum.html").read_bytes()
        sources = [notes]
        for include in re.findall(r"{{< include ([_\w.-]+\.html) >}}", notes):
            data = (folder / include).read_text(encoding="utf-8")
            files[target + include] = data.encode()
            sources.append(data)
        for asset in sorted(set(re.findall(r"assets/[A-Za-z0-9_./-]+", "\n".join(sources)))):
            if Path(asset).suffix.lower() not in EXTENSIONS or ".." in Path(asset).parts:
                raise ValueError(f"Check reference in {section}: {asset}")
            files[target + asset] = (folder / asset).read_bytes()

    index.extend(["", "## Lab guides", ""])
    for lab in labs:
        index.append(f"- [{lab.parent.name} · {lab.stem}]({lab.relative_to(guides).as_posix()})")
    index.extend(["", "Check Canvas for the current assignment and submission requirements."])
    files["Course_Index.md"] = ("\n".join(index) + "\n").encode()

    # Preserve the original URL, folder layout and version protocol for existing installations.
    archive = output / (PACKAGE + ".zip")
    version = write_package(starter, archive, files)

    # Ship only first-use guides. A distinct manifest makes the first update fetch
    # all published lectures, even when both archives were built on the same day.
    setup = "Lab_Instructions/Lab01/Setup.md"
    light = {name: files[name] for name in (*GUIDES, setup)}
    light["Course_Index.md"] = (
        "# Applied Geophysics II · Start here\n\n"
        f"[Week 1 setup guide]({setup}) · [Lecture collection]({SITE})\n\n"
        "The starter includes your tutor instructions and templates. "
        "Run `update_course.py` from the course folder to download the latest lecture notes, "
        "figures and lab guides. Then reopen this file for the local lecture index.\n"
    ).encode()
    small = output / (PACKAGE + "-Starter.zip")
    write_package(starter, small, light)
    print(f"Student starter: {small.stat().st_size:,} bytes (no lectures)")
    metadata = {"version": version, "sha256": digest(archive.read_bytes()),
                "lectures": sections, "bytes": archive.stat().st_size}
    (output / "version.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"Full package {version}: {len(sections)} lectures, {len(files) + 1} course files, "
          f"{archive.stat().st_size:,} bytes")
    return metadata


if __name__ == "__main__":
    build()
