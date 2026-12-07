"""Poster design tokens (copied from the box design spec, DESIGN.md / tokens.json)
and the matplotlib style for print-size poster figures. Figures are drawn at
their exact placed size, so a font size here is the printed size."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from pathlib import Path  # noqa: E402

from matplotlib import font_manager  # noqa: E402

# Prefer static Inter files (exact weights) over a variable font when present.
for _d in [Path.home() / ".local/share/fonts", Path("/usr/share/fonts/truetype/inter")]:
    for _w in ["Regular", "SemiBold", "Bold"]:
        _f = _d / f"Inter-{_w}.ttf"
        if _f.exists():
            font_manager.fontManager.addfont(str(_f))

PALETTE = {
    "blue": "#00274C",
    "maize": "#FFCB05",
    "maize_dark": "#B07D00",
    "ink": "#1A1A1A",
    "gray_text": "#55606B",
    "gray_series": "#AEB6BF",
    "gray_grid": "#E3E7EB",
    "panel": "#F2F4F7",
    "maize_tint": "#FFF6D6",
    "white": "#FFFFFF",
}
SERIES = {
    "hgb": PALETTE["blue"],
    "eia_df": PALETTE["maize_dark"],
    "actual": PALETTE["ink"],
    "baseline_24": PALETTE["gray_series"],
    "baseline_168": PALETTE["gray_series"],
    "ridge": PALETTE["gray_series"],
    "knn": PALETTE["gray_series"],
}
FONT = "Inter"
FIG_MIN_PT = 24
TICK_PT = 24
LABEL_PT = 26
ANNOT_PT = 26
DPI = 300
# Placed size on the poster, inches (width, height). One story column is 11.05 in.
SIZES = {
    "fig1": (11.05, 5.4),
    "fig3": (11.05, 6.6),
    "fig2": (11.05, 6.0),
    "fig4": (11.05, 5.8),
}


def style():
    plt.rcParams.update({
        "font.family": [FONT, "DejaVu Sans"],
        "font.size": LABEL_PT,
        "axes.labelsize": LABEL_PT,
        "axes.labelcolor": PALETTE["gray_text"],
        "xtick.labelsize": TICK_PT,
        "ytick.labelsize": TICK_PT,
        "xtick.color": PALETTE["gray_text"],
        "ytick.color": PALETTE["gray_text"],
        "legend.fontsize": TICK_PT,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.edgecolor": PALETTE["gray_series"],
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": PALETTE["gray_grid"],
        "grid.linewidth": 1.2,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "axes.titlesize": LABEL_PT,
        "pdf.fonttype": 42,
        "savefig.facecolor": "white",
    })
