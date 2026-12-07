"""The public repo has an MIT license and no course-internal or personal items."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SELF = Path(__file__).resolve()
BINARY = {".parquet", ".png", ".pdf", ".zip", ".gz", ".pkl"}
FORBIDDEN = [
    r"gh[pousr]_[A-Za-z0-9]{20,}",
    r"/home/box",
    r"MainJojoVault",
    r"01 RAW",
    r"umich\.instructure\.com",
    r"/workspace/",
    r"scored 50/50",
    r"W" + r"yatt",
]


def tracked_files():
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [ROOT / f for f in out.splitlines()]


def test_requirements_checklist_not_tracked():
    assert ROOT / "docs/REQUIREMENTS.md" not in tracked_files()


def test_mit_license():
    text = (ROOT / "LICENSE").read_text()
    assert "MIT License" in text and "Jor-El Santos" in text


def test_no_forbidden_patterns():
    hits = []
    for f in tracked_files():
        if f.resolve() == SELF or f.suffix in BINARY or not f.is_file():
            continue
        text = f.read_text(errors="ignore")
        for pat in FORBIDDEN:
            if re.search(pat, text):
                hits.append(f"{f.relative_to(ROOT)}: {pat}")
    assert not hits, hits
