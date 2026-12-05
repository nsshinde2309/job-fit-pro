#!/usr/bin/env python3
"""Copy shared rubrics into each skill and zip it into dist/."""
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
DIST.mkdir(exist_ok=True)
for skill in sorted((ROOT / "skills").iterdir()):
    if not (skill / "SKILL.md").is_file():
        continue
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / skill.name
        shutil.copytree(skill, out, ignore=shutil.ignore_patterns("__pycache__"))
        refs = out / "references"
        refs.mkdir(exist_ok=True)
        for rubric in (ROOT / "rubrics").glob("*.md"):
            shutil.copy(rubric, refs / rubric.name)
        shutil.make_archive(str(DIST / skill.name), "zip", tmp, skill.name)
    print("built", DIST / f"{skill.name}.zip")
