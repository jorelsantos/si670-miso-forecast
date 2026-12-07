"""DTE corner link: share of 2025 weekday MISO daily demand peaks that fall in
DTE's D1.11 peak window (Mon-Fri 3:00-6:59 PM Eastern). Reads the clean data
only; no model involved."""
import json
from pathlib import Path

from miso.data import load_main

RESULTS = Path(__file__).resolve().parents[1] / "results"


def main():
    d = load_main()
    d = d[d["timestamp_central"].dt.year == 2025].dropna(subset=["demand_mw"]).copy()
    d["date"] = d["timestamp_central"].dt.date
    pk = d.loc[d.groupby("date")["demand_mw"].idxmax()]
    et = pk["timestamp_central"].dt.tz_convert("America/Detroit")
    wk = et.dt.day_of_week < 5
    inwin = (et.dt.hour >= 15) & (et.dt.hour < 19)
    summer = et.dt.month.isin([6, 7, 8, 9])
    out = {
        "window": "Mon-Fri 15:00-18:59 America/Detroit (DTE D1.11 peak)",
        "year": 2025,
        "weekday_days": int(wk.sum()),
        "weekday_peaks_in_window": int((wk & inwin).sum()),
        "summer_weekday_days_jun_sep": int((wk & summer).sum()),
        "summer_weekday_peaks_in_window": int((wk & summer & inwin).sum()),
    }
    out["weekday_share_pct"] = round(100 * out["weekday_peaks_in_window"] / out["weekday_days"], 1)
    out["summer_weekday_share_pct"] = round(100 * out["summer_weekday_peaks_in_window"] / out["summer_weekday_days_jun_sep"], 1)
    (RESULTS / "dte_peak_window.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
