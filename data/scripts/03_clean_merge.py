"""Data prep
Step 3: clean + merge MISO EIA-930 demand with station temperatures into one hourly table.
 - No feature engineering (no lags, no degree days, no calendar features) and no modeling.
 - Time convention: timestamp_utc = START of the hour (EIA gives END of hour; kept as eia_utc_hour_end).
   timestamp_central = same instant in America/Chicago (DST aware).
 - Short gaps (<=3 consecutive hours) in demand / EIA day-ahead forecast / station temps are linearly
   interpolated and FLAGGED. Longer gaps stay NaN. Outliers are only FLAGGED, never removed.
Outputs: clean/miso_hourly.{parquet,csv} (2021-2025), clean/miso_hourly_2026_ytd.{parquet,csv},
         notes/gap_report.csv, notes/clean_stats.json
"""
import os, json, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
RAW, CLEAN, NOTES = (os.path.join(ROOT, d) for d in ("raw", "clean", "notes"))
MAXGAP = 3
STATIONS = {  # short name: (ISD id, IEM id, label)
 "MSP": ("72658014922", "MSP"), "DTW": ("72537094847", "DTW"), "IND": ("72438093819", "IND"),
 "STL": ("72434013994", "STL"), "LIT": ("72340313963", "LIT"), "MSY": ("72231012916", "MSY"),
 "DSM": ("72546014933", "DSM")}
stats = {}

def fill_short(s, maxgap=MAXGAP):
    """Linear interpolation of NaN runs of length <= maxgap (interior only). Returns (filled, flag)."""
    isn = s.isna()
    run_id = (isn != isn.shift()).cumsum()
    run_len = isn.groupby(run_id).transform("sum")
    interior = s.ffill().notna() & s.bfill().notna()
    short = isn & (run_len <= maxgap) & interior
    filled = s.interpolate(limit_area="inside")
    out = s.copy(); out[short] = filled[short]
    return out, short.astype(int)

def gap_runs(s, name):
    isn = s.isna(); rid = (isn != isn.shift()).cumsum()
    rows = []
    for _, g in s[isn].groupby(rid[isn]):
        rows.append({"variable": name, "start_utc": g.index[0], "end_utc": g.index[-1], "hours": len(g)})
    return rows

# ---------------- EIA-930 ----------------
e = pd.read_csv(os.path.join(RAW, "miso_eia930_extract.csv"), low_memory=False)
e["eia_utc_hour_end"] = pd.to_datetime(e["UTC Time at End of Hour"], format="%m/%d/%Y %I:%M:%S %p")
e["eia_local_hour_end"] = pd.to_datetime(e["Local Time at End of Hour"], format="%m/%d/%Y %I:%M:%S %p")
off = (e["eia_utc_hour_end"] - e["eia_local_hour_end"]).dt.total_seconds() / 3600
stats["eia_local_minus_utc_offsets_hours"] = sorted(off.unique().tolist())   # expect single value (fixed EST)
stats["eia_raw_rows"] = len(e)
stats["eia_duplicate_utc_rows"] = int(e["eia_utc_hour_end"].duplicated().sum())
e = e.drop_duplicates("eia_utc_hour_end").sort_values("eia_utc_hour_end")
e["timestamp_utc"] = e["eia_utc_hour_end"] - pd.Timedelta(hours=1)
e = e.set_index("timestamp_utc")
full_idx = pd.date_range(e.index.min(), e.index.max(), freq="h")
stats["eia_missing_hour_rows"] = int(len(full_idx.difference(e.index)))
e = e.reindex(full_idx); e.index.name = "timestamp_utc"
d = pd.DataFrame(index=e.index)
d["eia_utc_hour_end"] = d.index + pd.Timedelta(hours=1)
d["demand_mw"] = e["Demand (MW)"]
d["demand_forecast_eia_mw"] = e["Demand Forecast (MW)"]
d["demand_adjusted_eia_mw"] = e["Demand (MW) (Adjusted)"]
d["net_generation_mw"] = e["Net Generation (MW)"]
d["total_interchange_mw"] = e["Total Interchange (MW)"]
d["eia_demand_imputed_flag"] = e["Demand (MW) (Imputed)"].notna().astype(int)
# trim trailing hours with no published actual demand (future forecast-only rows)
last_d = d["demand_mw"].last_valid_index()
stats["eia_last_hour_with_actual_demand_utc"] = str(last_d)
d = d.loc[:last_d]

# gap report (before filling)
gaps = []
for c in ["demand_mw", "demand_forecast_eia_mw", "net_generation_mw"]:
    gaps += gap_runs(d[c], c)

# EIA anomaly flags (computed on raw values, before interpolation)
d["flag_demand_nonpositive"] = (d["demand_mw"] <= 0).astype(int)
d["flag_forecast_nonpositive"] = (d["demand_forecast_eia_mw"] <= 0).astype(int)
prev = d["demand_mw"].shift(1)
d["flag_demand_hourly_jump"] = ((d["demand_mw"] - prev).abs() / prev > 0.15).astype(int)  # >15% change vs prior hour
ratio = d["demand_mw"] / d["demand_forecast_eia_mw"]
d["flag_demand_vs_forecast_gt25pct"] = ((ratio - 1).abs() > 0.25).astype(int)
d["flag_eia_adjusted_differs"] = ((d["demand_adjusted_eia_mw"] - d["demand_mw"]).abs() > 0.5).astype(int)
# treat non-positive values as missing for interpolation purposes (still flagged above)
dm = d["demand_mw"].mask(d["demand_mw"] <= 0)
fm = d["demand_forecast_eia_mw"].mask(d["demand_forecast_eia_mw"] <= 0)
d["demand_mw"], d["demand_interp_flag"] = fill_short(dm)
d["demand_forecast_eia_mw"], d["forecast_interp_flag"] = fill_short(fm)

# rolling z-score of demand by Central hour-of-day (centered 31-day window of same-hour values; FLAG ONLY)
d["timestamp_central"] = d.index.tz_localize("UTC").tz_convert("America/Chicago")
hod = d["timestamp_central"].dt.hour
z = pd.Series(np.nan, index=d.index)
for h in range(24):
    s = d["demand_mw"][hod == h]
    mu = s.rolling(31, center=True, min_periods=15).mean(); sd = s.rolling(31, center=True, min_periods=15).std()
    z[s.index] = (s - mu) / sd
d["demand_z_rolling_hod"] = z
d["flag_demand_outlier_z4"] = (z.abs() > 4).astype(int)
d["flag_demand_outlier_z3"] = (z.abs() > 3).astype(int)

# ---------------- Weather ----------------
def load_isd(sid):
    fr = []
    for y in range(2021, 2026):
        p = os.path.join(RAW, "noaa_isd", f"{sid}_{y}.csv")
        x = pd.read_csv(p, usecols=["DATE", "REPORT_TYPE", "TMP"], low_memory=False)
        fr.append(x[x["REPORT_TYPE"].isin(["FM-15", "FM-16"])])   # METAR / SPECI only
    x = pd.concat(fr)
    val = x["TMP"].str.split(",", expand=True)
    t = pd.to_numeric(val[0], errors="coerce"); q = val[1]
    ok = (t != 9999) & ~q.isin(["2", "3", "6", "7"])             # drop missing + suspect/erroneous QC
    x = x[ok].copy(); x["temp_f"] = t[ok] / 10 * 9 / 5 + 32
    x["obs"] = pd.to_datetime(x["DATE"]); return x[["obs", "temp_f"]]

def load_iem(code):
    x = pd.read_csv(os.path.join(RAW, "iem_asos", f"{code}_2021-01-01_2026-12-06.csv"), na_values=["M"])
    x["obs"] = pd.to_datetime(x["valid"]); x["temp_f"] = pd.to_numeric(x["tmpf"], errors="coerce")
    return x.dropna(subset=["temp_f"])[["obs", "temp_f"]]

def to_hourly(x, idx):
    """Assign each observation to the nearest top-of-hour (UTC); keep the one closest to the hour."""
    x = x.copy(); x["hr"] = x["obs"].dt.round("h"); x["dt"] = (x["obs"] - x["hr"]).abs()
    x = x.sort_values("dt").drop_duplicates("hr")
    return x.set_index("hr")["temp_f"].reindex(idx)

wx_stats = {}
for st, (sid, iem) in STATIONS.items():
    isd = to_hourly(load_isd(sid), d.index)
    iem_h = to_hourly(load_iem(iem), d.index)
    both = isd.notna() & iem_h.notna()
    wx_stats[st] = {"isd_hours": int(isd.notna().sum()), "iem_hours": int(iem_h.notna().sum()),
                    "overlap_hours": int(both.sum()),
                    "isd_vs_iem_mean_abs_diff_F": float((isd[both] - iem_h[both]).abs().mean()),
                    "isd_vs_iem_max_abs_diff_F": float((isd[both] - iem_h[both]).abs().max())}
    t = isd.copy(); src = pd.Series(np.where(isd.notna(), "isd", ""), index=d.index)
    fillfrom = t.isna() & iem_h.notna(); t[fillfrom] = iem_h[fillfrom]; src[fillfrom] = "iem"
    gaps += gap_runs(t, f"temp_f_{st}")
    t2, flag = fill_short(t)
    d[f"temp_f_{st}"] = t2.round(1); d[f"temp_interp_flag_{st}"] = flag
    d[f"temp_jump_gt20F_{st}"] = ((t2 - t2.shift(1)).abs() > 20).astype(int)  # flag only
    d[f"temp_source_{st}"] = src.where(t.notna() | (flag == 1), "").replace("", np.nan)
    wx_stats[st]["from_isd_final"] = int((src == "isd").sum()); wx_stats[st]["from_iem_final"] = int((src == "iem").sum())
    wx_stats[st]["still_missing_after_fill"] = int(t2.isna().sum())
    wx_stats[st]["interpolated_hours"] = int(flag.sum())
    wx_stats[st]["implausible_temp_hours(<-50F or >125F)"] = int(((t2 < -50) | (t2 > 125)).sum())
stats["weather"] = wx_stats

# ---------------- write ----------------
d = d.reset_index()
d.insert(1, "timestamp_central", d.pop("timestamp_central").reset_index(drop=True))
cols = ["timestamp_utc", "timestamp_central", "eia_utc_hour_end", "demand_mw", "demand_forecast_eia_mw",
        "demand_adjusted_eia_mw", "net_generation_mw", "total_interchange_mw", "demand_interp_flag",
        "forecast_interp_flag", "eia_demand_imputed_flag", "demand_z_rolling_hod", "flag_demand_outlier_z4", "flag_demand_outlier_z3",
        "flag_demand_nonpositive", "flag_forecast_nonpositive", "flag_demand_hourly_jump",
        "flag_demand_vs_forecast_gt25pct", "flag_eia_adjusted_differs"]
for st in STATIONS: cols += [f"temp_f_{st}", f"temp_interp_flag_{st}", f"temp_jump_gt20F_{st}", f"temp_source_{st}"]
d = d[cols]
d["demand_z_rolling_hod"] = d["demand_z_rolling_hod"].round(3)
cut = pd.Timestamp("2026-01-01 00:00", tz="America/Chicago")
main = d[d["timestamp_central"] < cut]; ytd = d[d["timestamp_central"] >= cut]
main = main[main["timestamp_central"] >= pd.Timestamp("2021-01-01 00:00", tz="America/Chicago")]
for name, df in (("miso_hourly", main), ("miso_hourly_2026_ytd", ytd)):
    df.to_parquet(os.path.join(CLEAN, name + ".parquet"), index=False)
    c = df.copy(); c["timestamp_utc"] = c["timestamp_utc"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    c["timestamp_central"] = c["timestamp_central"].dt.strftime("%Y-%m-%d %H:%M:%S%z")
    c["eia_utc_hour_end"] = c["eia_utc_hour_end"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    c.to_csv(os.path.join(CLEAN, name + ".csv"), index=False)
    stats[name + "_rows"] = len(df)
pd.DataFrame(gaps).sort_values(["variable", "start_utc"]).to_csv(os.path.join(NOTES, "gap_report.csv"), index=False)
json.dump(stats, open(os.path.join(NOTES, "clean_stats.json"), "w"), indent=1, default=str)
print(json.dumps(stats, indent=1, default=str))
