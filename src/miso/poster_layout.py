"""Text measurement for the poster build and its layout test. Uses Inter font
metrics when the font files are installed (DejaVu Sans otherwise, which is
wider, so the estimate stays safe)."""
import re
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


COLOR_MARK = re.compile(r"\*\*(.+?)\*\*|\{(me|miso)\|(.+?)\}")


def segments(text: str, bold=False):
    """Split markup into (text, bold, color_key) pieces.
    **text** = bold. {me|text} = bold in my-model blue. {miso|text} = bold in MISO gold."""
    out, pos = [], 0
    for m in COLOR_MARK.finditer(text):
        if m.start() > pos:
            out.append((text[pos:m.start()], bold, None))
        if m.group(1) is not None:
            out.append((m.group(1), True, None))
        else:
            out.append((m.group(3), True, m.group(2)))
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], bold, None))
    return out or [("", bold, None)]


def rich_width_in(text: str, size_pt: float, family="Inter", bold=False) -> float:
    return sum(text_width_in(t, size_pt, family, b) / WIDTH_SAFETY for t, b, _ in segments(text, bold)) * WIDTH_SAFETY


def wrap_rich(text: str, size_pt: float, width_in: float, family="Inter", bold=False):
    """Greedy wrap that keeps **bold** markup. Returns lines; each line is a
    list of units; each unit is a list of (text, bold) pieces with no space
    inside it (punctuation after a bold span stays glued to it)."""
    units, prev_space = [], True
    for t, b, key in segments(text, bold):
        for k, part in enumerate(t.split(" ")):
            if not part:
                continue
            if k == 0 and not prev_space and units:
                units[-1].append((part, b, key))
            else:
                units.append([(part, b, key)])
        prev_space = t.endswith(" ")
    space = text_width_in(" ", size_pt, family, False)
    lines, cur, cur_w = [], [], 0.0
    for u in units:
        uw = sum(text_width_in(x, size_pt, family, b) for x, b, _ in u)
        if cur and cur_w + space + uw > width_in:
            lines.append(cur)
            cur, cur_w = [], 0.0
        if cur:
            cur_w += space
        cur.append(u)
        cur_w += uw
    lines.append(cur)
    return lines
