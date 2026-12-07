"""The built poster (reports/poster/poster.pptx) meets the print type rule,
has no overlapping text or pictures, and every text box fits its text."""
from itertools import combinations
from pathlib import Path

import pytest

pptx = pytest.importorskip("pptx")
from pptx.util import Emu  # noqa: E402

from miso.poster_layout import font_path, height_in  # noqa: E402
from miso.poster_style import SIZES  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PPTX = ROOT / "reports/poster/poster.pptx"
SMALL_OK = ("References", "QR", "Footer")

if not PPTX.exists():
    pytest.skip("poster not built", allow_module_level=True)

SLIDE = pptx.Presentation(PPTX)
SHAPES = list(SLIDE.slides[0].shapes)


def inch(v):
    return Emu(v).inches


def runs():
    for s in SHAPES:
        if s.has_text_frame:
            for p in s.text_frame.paragraphs:
                for r in p.runs:
                    if r.text.strip():
                        yield s, p, r


def test_page_size():
    assert round(inch(SLIDE.slide_width), 3) == 48 and round(inch(SLIDE.slide_height), 3) == 36


def test_type_rule():
    bad = []
    for s, _, r in runs():
        pt = r.font.size.pt
        floor = 20 if s.name.startswith(SMALL_OK) else 24
        if pt < floor or pt < 18:
            bad.append((s.name, pt, r.text[:30]))
    assert not bad, bad


def test_no_overlaps():
    boxes = [(s.name, inch(s.left), inch(s.top), inch(s.left + s.width), inch(s.top + s.height))
             for s in SHAPES if not s.name.startswith("BG")]
    hits = []
    for a, b in combinations(boxes, 2):
        if min(a[3], b[3]) - max(a[1], b[1]) > 0.01 and min(a[4], b[4]) - max(a[2], b[2]) > 0.01:
            hits.append((a[0], b[0]))
    assert not hits, hits


def test_inside_page():
    for s in SHAPES:
        assert inch(s.left) >= -0.001 and inch(s.top) >= -0.001, s.name
        assert inch(s.left + s.width) <= 48.001 and inch(s.top + s.height) <= 36.001, s.name


@pytest.mark.skipif("Inter" not in font_path("Inter", False), reason="Inter font not installed; fit estimate needs its metrics")
def test_text_fits_boxes():
    bad = []
    for s in SHAPES:
        if not s.has_text_frame or s.name.startswith("Header chip") or not s.text_frame.text.strip():
            continue
        need = 0.0
        for p in s.text_frame.paragraphs:
            r = p.runs[0]
            marl = int(p._p.pPr.get("marL", 0)) if p._p.pPr is not None else 0
            w = inch(s.width) - inch(marl)
            fam = r.font.name or "Inter"
            line = p.line_spacing.pt / r.font.size.pt
            need += height_in(p.text, r.font.size.pt, w, fam, bool(r.font.bold), line)
            need += (p.space_before.pt if p.space_before is not None else 0) / 72
        if need > inch(s.height) + 0.02:
            bad.append((s.name, round(need, 2), round(inch(s.height), 2)))
    assert not bad, bad


def test_figures_at_true_size():
    pics = {s.name.split()[-1]: s for s in SHAPES if s.name.startswith("Figure ")}
    assert set(pics) == set(SIZES)
    for k, s in pics.items():
        assert (round(inch(s.width), 2), round(inch(s.height), 2)) == SIZES[k], k


def test_no_number_wall():
    texts = [s.text_frame.text for s in SHAPES if s.has_text_frame]
    assert not any("Numbers box" in t or "results/test_2025_scores.csv" in t for t in texts)
