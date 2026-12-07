"""Text measurement for the poster build and its layout test. Uses Inter font
metrics when the font files are installed (DejaVu Sans otherwise, which is
wider, so the estimate stays safe)."""
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

LINE = 1.25  # exact line spacing, multiple of font size
WIDTH_SAFETY = 1.04
FONT_DIRS = [Path.home() / ".local/share/fonts", Path("/usr/share/fonts/truetype/inter"),
             Path("/usr/share/fonts/opentype/inter")]
FILES = {
    ("Inter", False): "Inter-Regular.ttf",
    ("Inter", True): "Inter-Bold.ttf",
    ("Inter Display", False): "InterDisplay-Regular.ttf",
    ("Inter Display", True): "InterDisplay-Bold.ttf",
}
FALLBACK = {False: "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", True: "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"}


@lru_cache(maxsize=None)
def font_path(family: str, bold: bool) -> str:
    name = FILES.get((family, bold), FILES[("Inter", bold)])
    for d in FONT_DIRS:
        if (d / name).exists():
            return str(d / name)
    return FALLBACK[bold]


@lru_cache(maxsize=None)
def _font(family: str, bold: bool):
    return ImageFont.truetype(font_path(family, bold), 400)  # 400 px = scale reference


def text_width_in(text: str, size_pt: float, family="Inter", bold=False) -> float:
    return _font(family, bold).getlength(text) / 400 * size_pt / 72 * WIDTH_SAFETY


def wrap(text: str, size_pt: float, width_in: float, family="Inter", bold=False):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and text_width_in(trial, size_pt, family, bold) > width_in:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines or [""]


def height_in(text: str, size_pt: float, width_in: float, family="Inter", bold=False, line=LINE) -> float:
    return len(wrap(text, size_pt, width_in, family, bold)) * size_pt * line / 72
