"""Every number in the poster numbers box (reports/poster/OUTLINE.md) must
match its source file. Each spec renders the exact expected line."""
import json
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"
OUTLINES = [ROOT / "reports/poster/OUTLINE.md"]


def _csv(name):
    return pd.read_csv(R / name)


def _score(model, col="mape", f="test_2025_scores.csv"):
    d = _csv(f)
    return float(d.loc[d["model"] == model, col].iloc[0])


def _slice(kind, label, model):
    d = _csv("slices_2025.csv")
    return float(d[(d.slice_type == kind) & (d.slice == label) & (d.model == model)]["mape"].iloc[0])


def _annual(year, model, col="mean_resid_mw", hours="all"):
    d = _csv("drift_annual.csv")
    return float(d[(d.year == year) & (d.model == model) & (d.hours == hours)][col].iloc[0])


def _json(name, *keys):
    v = json.loads((R / name).read_text())
    for k in keys:
        v = v[k]
    return v


def _months_pos(model):
    d = _csv("drift_monthly_2025.csv")
    d = d[d.model == model]
    return int((d.mean_resid_mw > 0).sum()), int((d.ci_lo > 0).sum())


SPEC = [
    ("HGB 2025 MAPE", lambda: f"{_score('hgb'):.3f}%", "results/test_2025_scores.csv"),
    ("EIA day-ahead 2025 MAPE", lambda: f"{_score('eia_df'):.3f}%", "results/test_2025_scores.csv"),
    ("Gap HGB minus EIA", lambda: f"{_score('hgb') - _score('eia_df'):.3f} points", "results/test_2025_scores.csv"),
    ("Ridge 2025 MAPE", lambda: f"{_score('ridge'):.3f}%", "results/test_2025_scores.csv"),
    ("k-NN 2025 MAPE", lambda: f"{_score('knn'):.3f}%", "results/test_2025_scores.csv"),
    ("Same hour yesterday 2025 MAPE", lambda: f"{_score('baseline_24'):.3f}%", "results/test_2025_scores.csv"),
    ("Same hour last week 2025 MAPE", lambda: f"{_score('baseline_168'):.3f}%", "results/test_2025_scores.csv"),
    ("HGB 2025 MAE", lambda: f"{_score('hgb', 'mae'):,.0f} MW", "results/test_2025_scores.csv"),
    ("EIA 2025 MAE", lambda: f"{_score('eia_df', 'mae'):,.0f} MW", "results/test_2025_scores.csv"),
    ("2025 test hours", lambda: f"{int(_score('hgb', 'n')):,}", "results/test_2025_scores.csv"),
    ("S1 target (must)", lambda: f"{_json('targets_check.json', 'thresholds', 'S1_must'):.3f}% met={_json('targets_check.json', 'S1_must_le_0.90B')}", "results/targets_check.json"),
    ("S1+ target (stretch)", lambda: f"{_json('targets_check.json', 'thresholds', 'S1plus'):.3f}% met={_json('targets_check.json', 'S1plus_le_0.80B')}", "results/targets_check.json"),
    ("S2 target (within 1 point of EIA)", lambda: f"{_json('targets_check.json', 'thresholds', 'S2'):.3f}% met={_json('targets_check.json', 'S2_le_eia_plus_1pt')}", "results/targets_check.json"),
    ("HGB strict 48 h lag MAPE", lambda: f"{_score('hgb_strict_10am_lag48', f='test_2025_strict_scores.csv'):.3f}%", "results/test_2025_strict_scores.csv"),
    ("Heat-wave days HGB MAPE", lambda: f"{_slice('heatwave', 'heatwave_day', 'hgb'):.2f}%", "results/slices_2025.csv"),
    ("Heat-wave days yesterday-baseline MAPE", lambda: f"{_slice('heatwave', 'heatwave_day', 'baseline_24'):.2f}%", "results/slices_2025.csv"),
    ("Heat-wave days EIA MAPE", lambda: f"{_slice('heatwave', 'heatwave_day', 'eia_df'):.2f}%", "results/slices_2025.csv"),
    ("Heat-wave days count and threshold", lambda: f"{_json('slices_meta.json', 'heatwave_days_2025')} days, {_json('slices_meta.json', 'heatwave_threshold_f'):.2f} F", "results/slices_meta.json"),
    ("Top 5% demand hours HGB MAPE", lambda: f"{_slice('peak5pct', 'top5pct', 'hgb'):.2f}%", "results/slices_2025.csv"),
    ("Top 5% demand hours yesterday-baseline MAPE", lambda: f"{_slice('peak5pct', 'top5pct', 'baseline_24'):.2f}%", "results/slices_2025.csv"),
    ("HGB 2025 annual mean residual", lambda: f"{_annual(2025, 'hgb'):+,.0f} MW [{_annual(2025, 'hgb', 'ci_lo'):+,.0f}, {_annual(2025, 'hgb', 'ci_hi'):+,.0f}]", "results/drift_annual.csv"),
    ("HGB 2022 annual mean residual", lambda: f"{_annual(2022, 'hgb'):+,.0f} MW", "results/drift_annual.csv"),
    ("EIA annual mean residual 2022 to 2025", lambda: " / ".join(f"{_annual(y, 'eia_df'):+,.0f}" for y in [2022, 2023, 2024, 2025]) + " MW", "results/drift_annual.csv"),
    ("EIA mean residual 2026 YTD", lambda: f"{_score('eia_df', 'mean_resid_mw', 'stress_2026_scores.csv'):+,.0f} MW", "results/stress_2026_scores.csv"),
    ("HGB mean residual 2026 YTD", lambda: f"{_score('hgb', 'mean_resid_mw', 'stress_2026_scores.csv'):+,.0f} MW", "results/stress_2026_scores.csv"),
    ("HGB 2025 months above 0 / interval above 0", lambda: "{} / {} of 12".format(*_months_pos("hgb")), "results/drift_monthly_2025.csv"),
    ("DTE window share of 2025 summer weekday MISO peaks", lambda: f"{_json('dte_peak_window.json', 'summer_weekday_peaks_in_window')} of {_json('dte_peak_window.json', 'summer_weekday_days_jun_sep')} ({_json('dte_peak_window.json', 'summer_weekday_share_pct')}%)", "results/dte_peak_window.json"),
]


def render_box():
    return "\n".join(f"- {label}: {fn()} ({src})" for label, fn, src in SPEC)


@pytest.mark.parametrize("outline", OUTLINES, ids=lambda p: p.name)
def test_numbers_box_matches_results(outline):
    text = outline.read_text()
    missing = [f"- {label}: {fn()} ({src})" for label, fn, src in SPEC if f"- {label}: {fn()} ({src})" not in text]
    assert not missing, missing


if __name__ == "__main__":
    print(render_box())
