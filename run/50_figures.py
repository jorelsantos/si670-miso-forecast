"""Step 25 / U2: poster and report figures plus Markdown tables, from saved
results only. Reads the frozen predictions; never refits or rescores."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from miso.data import STATIONS, add_split_cols, load_main
from miso.drift import to_central
from miso.plots import COLORS, LABELS, new_fig, save

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
FIGS = ROOT / "reports" / "figures"
_LOCKED = json.loads((ROOT / "docs" / "locked_targets.json").read_text())
S1_MUST = round(_LOCKED["B_mape_pct"] * _LOCKED["S1_must_factor"], 3)


def fig1_demand_vs_temp():
    df = add_split_cols(load_main())
    df = df[df["year_ct"].between(2021, 2024)]
    t = df[[f"temp_f_{s}" for s in STATIONS]].mean(axis=1)
    d = pd.DataFrame({"date": df["timestamp_central"].dt.date, "t": t, "y": df["demand_mw"]}).groupby("date").mean()
    fig, ax = new_fig()
    ax.scatter(d["t"], d["y"] / 1000, s=10, alpha=0.4, color=COLORS["ridge"], edgecolor="none")
    ax.set_xlabel("Daily mean temperature, 7-station average (\u00b0F)")
    ax.set_ylabel("Daily mean demand (GW)")
    ax.text(0.01, 0.97, "Train years 2021 to 2024, one dot per day", transform=ax.transAxes, va="top", fontsize=15)
    save(fig, FIGS, "fig1_demand_vs_temp")


def fig2_summer_week(p, ct):
    """Up to 7 full days around the July 2025 peak day. Some 2025 hours have
    no usable row (missing demand on Jul 24 removes Jul 24-25 and one Jul 31
    lag), so the window is the longest run of complete days (24 rows) that
    contains the peak day, capped at 7 days."""
    jul = (ct.dt.year == 2025) & (ct.dt.month == 7)
    peak_day = ct[p.loc[jul, "y"].idxmax()].normalize()
    counts = ct.dt.normalize().value_counts()
    full = lambda d: counts.get(d, 0) == 24  # noqa: E731
    start = end = peak_day
    while (end - start).days < 6:
        nxt_lo, nxt_hi = start - pd.Timedelta(days=1), end + pd.Timedelta(days=1)
        if full(nxt_lo) and ((peak_day - start) <= (end - peak_day) or not full(nxt_hi)):
            start = nxt_lo
        elif full(nxt_hi):
            end = nxt_hi
        else:
            break
    m = (ct >= start) & (ct < end + pd.Timedelta(days=1))
    fig, ax = new_fig()
    for col, lw in [("y", 3.0), ("hgb", 2.2), ("eia_df", 2.2)]:
        key = "actual" if col == "y" else col
        ax.plot(ct[m].dt.tz_localize(None), p.loc[m, col] / 1000, color=COLORS[key], lw=lw, label=LABELS[key], ls="-" if col != "eia_df" else "--")
    ax.set_xlabel(f"Central time, {start:%b %d} to {end:%b %d, %Y} (peak hour {peak_day:%b %d})")
    ax.set_ylabel("Hourly demand (GW)")
    ax.legend(loc="upper left", frameon=False)
    fig.autofmt_xdate()
    save(fig, FIGS, "fig2_summer_week")
    return start, end


def fig3_mape_by_model(scores):
    order = ["baseline_168", "baseline_24", "ridge", "knn", "hgb", "eia_df"]
    s = scores.set_index("model").loc[order]
    fig, ax = new_fig()
    short = {"baseline_168": "Same hour\nlast week", "baseline_24": "Same hour\nyesterday", "ridge": "Ridge", "knn": "k-NN", "hgb": "Gradient\nboosting", "eia_df": "MISO\nday-ahead (EIA)"}
    bars = ax.bar([short[m] for m in order], s["mape"], color=[COLORS[m] for m in order])
    for b, v in zip(bars, s["mape"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.08, f"{v:.2f}%", ha="center", fontsize=16)
    ax.axhline(S1_MUST, color="black", ls=":", lw=2, label=f"S1 target {S1_MUST:.3f}% (locked before the test)")
    ax.set_ylabel("2025 MAPE (%)")
    ax.set_xlabel("Method (2025 test year, 8,691 hours)")
    ax.legend(frameon=False)
    save(fig, FIGS, "fig3_mape_by_model")


def fig4_drift_monthly(dm):
    fig, ax = new_fig()
    models = ["ridge", "hgb", "knn", "eia_df"]
    offs = np.linspace(-0.24, 0.24, len(models))
    for o, m in zip(offs, models):
        d = dm[dm["model"] == m].sort_values("month")
        x = d["month"] + o
        ax.errorbar(x, d["mean_resid_mw"], yerr=[d["mean_resid_mw"] - d["ci_lo"], d["ci_hi"] - d["mean_resid_mw"]], fmt="o-", color=COLORS[m], label=LABELS[m], lw=2, ms=7, capsize=3)
    ax.axhline(0, color="black", lw=1.5)
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    ax.set_xlabel("Month of 2025 (bars: 95% day-level bootstrap interval)")
    ax.set_ylabel("Mean residual, actual minus forecast (MW)")
    ax.legend(frameon=False, ncol=2, loc="lower left")
    save(fig, FIGS, "fig4_drift_monthly")


def fig5_mape_by_hour(sl):
    h = sl[sl["slice_type"] == "hour"].copy()
    h["slice"] = h["slice"].astype(int)
    fig, ax = new_fig()
    for m in ["baseline_24", "hgb", "eia_df"]:
        d = h[h["model"] == m].sort_values("slice")
        ax.plot(d["slice"], d["mape"], "o-", color=COLORS[m], label=LABELS[m], lw=2.5, ms=7)
    ax.set_xticks(range(0, 24, 2))
    ax.set_xlabel("Hour of day (Central time)")
    ax.set_ylabel("2025 MAPE (%)")
    ax.legend(frameon=False)
    save(fig, FIGS, "fig5_mape_by_hour")


def fig6_limits_slices(scores, sl, meta):
    models = ["baseline_24", "ridge", "hgb", "eia_df"]
    def pick(kind, label):
        return sl[(sl["slice_type"] == kind) & (sl["slice"] == label)].set_index("model")["mape"]

    groups = [
        ("All 2025 hours", scores.set_index("model")["mape"]),
        (f"Top 5% demand hours\n(at or above {meta['peak5pct_threshold_mw']:,.0f} MW)", pick("peak5pct", "top5pct")),
        (f"Heat-wave days (n = {meta['heatwave_days_2025']} days,\nmax at or above {meta['heatwave_threshold_f']:.1f}\u00b0F)", pick("heatwave", "heatwave_day")),
    ]
    fig, ax = new_fig()
    w = 0.2
    x = np.arange(len(groups))
    for i, m in enumerate(models):
        vals = [float(g.loc[m]) for _, g in groups]
        bars = ax.bar(x + (i - 1.5) * w, vals, w, color=COLORS[m], label=LABELS[m])
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.08, f"{v:.1f}", ha="center", fontsize=13)
    ax.set_xticks(x)
    ax.set_xticklabels([g for g, _ in groups])
    ax.set_ylabel("2025 MAPE (%)")
    ax.legend(frameon=False, loc="upper left")
    save(fig, FIGS, "fig6_limits_slices")


def md_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    return "\n".join(lines)


def tables(scores, sl, stress):
    s = scores.copy()
    s["model"] = s["model"].map(LABELS)
    s = s.round({"mae": 0, "mape": 3, "gap_to_eia_mape_pts": 3})
    k = sl[sl["slice_type"] != "hour"].copy()
    k["model"] = k["model"].map(LABELS)
    k = k.round({"mae": 0, "mape": 2})
    st = stress[["model", "mae", "mape", "n", "mean_resid_mw"]].copy()
    st["model"] = st["model"].map(LABELS)
    st = st.round({"mae": 0, "mape": 3, "mean_resid_mw": 0})
    text = [
        "<!-- Generated by run/50_figures.py from results/. Do not edit by hand. -->",
        "# Result tables",
        "",
        "## 2025 test scores (source: results/test_2025_scores.csv)",
        "",
        md_table(s),
        "",
        "## 2025 error slices (source: results/slices_2025.csv; thresholds in results/slices_meta.json)",
        "",
        md_table(k),
        "",
        "## 2026 year-to-date stress test, beyond the proposal (source: results/stress_2026_scores.csv)",
        "",
        md_table(st),
        "",
    ]
    (FIGS / "tables.md").write_text("\n".join(text))


def main():
    scores = pd.read_csv(RESULTS / "test_2025_scores.csv")
    p = pd.read_parquet(RESULTS / "preds_2025.parquet")
    ct = to_central(p["timestamp_utc"])
    dm = pd.read_csv(RESULTS / "drift_monthly_2025.csv")
    sl = pd.read_csv(RESULTS / "slices_2025.csv")
    meta = json.loads((RESULTS / "slices_meta.json").read_text())
    stress = pd.read_csv(RESULTS / "stress_2026_scores.csv")
    fig1_demand_vs_temp()
    start, end = fig2_summer_week(p, ct)
    fig3_mape_by_model(scores)
    fig4_drift_monthly(dm)
    fig5_mape_by_hour(sl)
    fig6_limits_slices(scores, sl, meta)
    tables(scores, sl, stress)
    print(f"summer week {start:%Y-%m-%d} to {end:%Y-%m-%d}; figures in {FIGS}")


if __name__ == "__main__":
    main()
