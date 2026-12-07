"""Poster figure variants are drawn at their placed size with no text below
24 pt, and the style module never sets a smaller size."""
import json
import re
from pathlib import Path

from PIL import Image

from miso import poster_style

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/figures/poster"


def test_style_sizes_at_least_24pt():
    assert min(poster_style.TICK_PT, poster_style.LABEL_PT, poster_style.ANNOT_PT, poster_style.FIG_MIN_PT) >= 24
    src = (ROOT / "run/52_poster_figures.py").read_text()
    literal = [int(x) for x in re.findall(r"fontsize=(\d+)", src)]
    assert all(x >= 24 for x in literal), literal


def test_manifest_fonts_and_pixel_size():
    man = json.loads((OUT / "manifest.json").read_text())
    assert set(man) == set(poster_style.SIZES)
    for name, m in man.items():
        assert m["min_font_pt"] >= 24, (name, m["min_font_pt"])
        assert m["n_text"] >= 2
        w_in, h_in = poster_style.SIZES[name]
        w, h = Image.open(OUT / f"{name}.png").size
        assert (w, h) == (round(w_in * 300), round(h_in * 300)), (name, w, h)
        assert (OUT / f"{name}.pdf").exists()
