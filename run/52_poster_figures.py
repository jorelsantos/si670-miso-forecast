"""P4: print-size poster figure variants from saved results only (never refits,
never rescores). Each figure is drawn at its exact placed size on the poster.
Writes reports/figures/poster/*.png (300 dpi), *.pdf, and manifest.json with
the size and the smallest font size in each figure."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.text import Text

from miso.data import STATIONS, add_split_cols, load_main
from miso.drift import to_central
from miso.poster_style import ANNOT_PT, DPI, PALETTE, SERIES, SIZES, style

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
OUT = ROOT / "reports" / "figures" / "poster"
_LOCKED = json.loads((ROOT / "docs" / "locked_targets.json").read_text())
S1_MUST = round(_LOCKED["B_mape_pct"] * _LOCKED["S1_must_factor"], 3)
MANIFEST = {}


def new(name):
    style()
    fig, ax = plt.subplots(figsize=SIZES[name], layout="constrained")
    return fig, ax


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.canvas.draw()
    sizes = [t.get_fontsize() for t in fig.findobj(Text) if t.get_text().strip() and t.get_visible()]
    fig.savefig(OUT / f"{name}.png", dpi=DPI)
    fig.savefig(OUT / f"{name}.pdf")
    plt.close(fig)
    MANIFEST[name] = {"size_in": list(SIZES[name]), "dpi": DPI, "min_font_pt": min(sizes), "n_text": len(sizes)}


def end_label(ax, x, y, text, color, dy=0.0):
    ax.annotate(text, (x, y), xytext=(18, dy), textcoords="offset points", color=color, fontsize=ANNOT_PT,
                fontweight="bold", va="center", ha="left", annotation_clip=False)


def fig1():
    df = add_split_cols(load_main())
    df = df[df["year_ct"].between(2021, 2024)]
    t = df[[f"temp_f_{s}" for s in STATIONS]].mean(axis=1)
    d = pd.DataFrame({"date": df["timestamp_central"].dt.date, "t": t, "y": df["demand_mw"]}).groupby("date").mean()
    fig, ax = new("fig1")
    ax.scatter(d["t"], d["y"] / 1000, s=28, alpha=0.35, color=PALETTE["blue"], edgecolor="none")
    ax.set_xlabel("Daily mean temperature, 7 airports (\u00b0F)")
    ax.set_ylabel("Demand (GW)")
    ax.grid(axis="x")
    save(fig, "fig1")


def fig2(p, ct):
    """Same window as the report figure: the longest run of complete days
    (24 rows) around the July 2025 peak day, capped at 7 days."""
    jul = (ct.dt.year == 2025) & (ct.dt.month == 7)
    peak_day = ct[p.loc[jul, "y"].idxmax()].normalize()
    counts = ct.dt.normalize().value_counts()
    full = lambda d: counts.get(d, 0) == 24  # noqa: E731
    start = end = peak_day
    while (end - start).days < 6:
        lo, hi = start - pd.Timedelta(days=1), end + pd.Timedelta(days=1)
        if full(lo) and ((peak_day - start) <= (end - peak_day) or not full(hi)):
            start = lo
        elif full(hi):
            end = hi
        else:
            break
    m = (ct >= start) & (ct < end + pd.Timedelta(days=1))
    x = ct[m].dt.tz_localize(None)
    fig, ax = new("fig2")
    labels = {"y": ("Actual", "actual", 4.0, "-"), "hgb": ("My model", "hgb", 3.2, "-"), "eia_df": ("MISO", "eia_df", 3.2, "--")}
    ends = {}
    for col, (lab, key, lw, ls) in labels.items():
        yv = p.loc[m, col] / 1000
        ax.plot(x, yv, color=SERIES[key], lw=lw, ls=ls)
        ends[col] = (x.iloc[-1], yv.iloc[-1], lab, SERIES[key])
    order = sorted(ends.values(), key=lambda e: e[1])
    for i, (xe, ye, lab, c) in enumerate(order):
        end_label(ax, xe, ye, lab, c, dy=(i - 1) * 26)
    ax.set_ylabel("Demand (GW)")
    days = pd.date_range(start, end, freq="D")
    ax.set_xticks(days + pd.Timedelta(hours=12))
    ax.set_xticklabels([f"Jul {d.day}" for d in days])
    ax.grid(axis="x", visible=False)
    save(fig, "fig2")
    return start, end


def fig3(scores):
    order = ["baseline_168", "baseline_24", "knn", "ridge", "hgb", "eia_df"]
    names = {"baseline_168": "Same hour last week", "baseline_24": "Same hour yesterday", "ridge": "Ridge",
             "knn": "k-nearest neighbors", "hgb": "Gradient boosting", "eia_df": "MISO's own forecast"}
    s = scores.set_index("model").loc[order, "mape"]
    fig, ax = new("fig3")
    y = np.arange(len(order))[::-1]
    ax.barh(y, s.values, color=[SERIES[m] for m in order], height=0.68, zorder=2)
    for yi, m, v in zip(y, order, s.values):
        bold = m in ("hgb", "eia_df")
        ax.text(v - 0.08, yi, f"{v:.2f}%", va="center", ha="right", fontsize=ANNOT_PT, zorder=3,
                color=PALETTE["white"] if bold else PALETTE["ink"], fontweight="bold" if bold else "normal")
    ax.set_yticks(y)
    ax.set_yticklabels([names[m] for m in order])
    for lab, m in zip(ax.get_yticklabels(), order):
        if m in ("hgb", "eia_df"):
            lab.set_color(SERIES[m])
            lab.set_fontweight("bold")
    ax.axvline(S1_MUST, color=PALETTE["ink"], ls=":", lw=2.5, zorder=1)
    ax.text(S1_MUST, len(order) - 0.35, f"Target set before testing: {S1_MUST:.2f}%", fontsize=24,
            color=PALETTE["ink"], ha="center", va="bottom", zorder=3,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 4})
    ax.set_xlim(0, max(s.values) * 1.05)
    ax.set_ylim(-0.6, len(order) + 0.35)
    ax.set_xlabel("2025 error, MAPE (%)")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x")
    save(fig, "fig3")


def fig4(dm):
    fig, ax = new("fig4")
    months = list(range(1, 13))
    for m in ["ridge", "knn"]:
        d = dm[dm["model"] == m].sort_values("month")
        ax.plot(d["month"], d["mean_resid_mw"], color=SERIES[m], lw=2.5, marker="o", ms=7)
    d = dm[dm["model"] == "hgb"].sort_values("month")
    ax.errorbar(d["month"], d["mean_resid_mw"], yerr=[d["mean_resid_mw"] - d["ci_lo"], d["ci_hi"] - d["mean_resid_mw"]],
                fmt="o-", color=SERIES["hgb"], lw=3.5, ms=11, capsize=5, elinewidth=2.5)
    ax.axhline(0, color=PALETTE["ink"], lw=1.8)
    ax.set_xticks(months)
    ax.set_xticklabels(["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"])
    ax.set_ylabel("Actual minus forecast (MW)")
    ax.set_xlim(0.5, 14.6)
    last = d.iloc[-1]
    end_label(ax, 12.15, last["mean_resid_mw"], "My model", SERIES["hgb"], dy=14)
    other = dm[(dm["model"] == "knn") & (dm["month"] == 12)]["mean_resid_mw"].iloc[0]
    end_label(ax, 12.15, other, "Other two", PALETTE["gray_text"], dy=22)
    save(fig, "fig4")


def main():
    scores = pd.read_csv(RESULTS / "test_2025_scores.csv")
    p = pd.read_parquet(RESULTS / "preds_2025.parquet")
    ct = to_central(p["timestamp_utc"])
    dm = pd.read_csv(RESULTS / "drift_monthly_2025.csv")
    fig1()
    start, end = fig2(p, ct)
    fig3(scores)
    fig4(dm)
    (OUT / "manifest.json").write_text(json.dumps(MANIFEST, indent=2) + "\n")
    print(f"poster figures in {OUT}; fig2 window {start:%Y-%m-%d} to {end:%Y-%m-%d}")


if __name__ == "__main__":
    main()
