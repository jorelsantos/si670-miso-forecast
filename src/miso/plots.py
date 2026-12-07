"""Poster and report figures. Axis labels and units only; no result claims in
titles. Each figure is saved as a 300 dpi PNG (12 x 7 in = 3600 x 2100 px)
and a vector PDF."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

FIGSIZE = (12, 7)
DPI = 300
# Okabe-Ito based, one fixed color per series in every figure
COLORS = {
    "actual": "#000000",
    "baseline_168": "#BFBFBF",
    "baseline_24": "#7F7F7F",
    "ridge": "#0072B2",
    "hgb": "#D55E00",
    "knn": "#009E73",
    "eia_df": "#E69F00",
}
LABELS = {
    "actual": "Actual demand",
    "baseline_168": "Same hour last week",
    "baseline_24": "Same hour yesterday",
    "ridge": "Ridge",
    "hgb": "Gradient boosting",
    "knn": "k-NN",
    "eia_df": "MISO day-ahead (EIA)",
}


def style():
    plt.rcParams.update({
        "font.size": 16,
        "axes.labelsize": 20,
        "xtick.labelsize": 16,
        "ytick.labelsize": 16,
        "legend.fontsize": 15,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.3,
        "pdf.fonttype": 42,
    })


def new_fig():
    style()
    return plt.subplots(figsize=FIGSIZE)


def save(fig, out_dir: Path, name: str):
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_dir / f"{name}.png", dpi=DPI)
    fig.savefig(out_dir / f"{name}.pdf")
    plt.close(fig)
