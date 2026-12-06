"""Data prep
Step 4: sanity summary (EIA's OWN forecast accuracy as a data-quality check, not a student model),
write notes/DATA_README.md and notes/demand_daily.png. No modeling, no features.
"""
import os, json, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
m = pd.read_parquet(f"{ROOT}/clean/miso_hourly.parquet"); y26 = pd.read_parquet(f"{ROOT}/clean/miso_hourly_2026_ytd.parquet")
st = json.load(open(f"{ROOT}/notes/clean_stats.json")); gaps = pd.read_csv(f"{ROOT}/notes/gap_report.csv")
S = ["MSP", "DTW", "IND", "STL", "LIT", "MSY", "DSM"]

def yearly(df):
    df = df.copy(); df["year"] = df["timestamp_central"].dt.year
    rows = []
    for y, g in df.groupby("year"):
        i = g["demand_mw"].idxmax(); ok = g[(g.demand_interp_flag == 0) & (g.forecast_interp_flag == 0)].dropna(subset=["demand_mw", "demand_forecast_eia_mw"])
        mape = (ok.demand_forecast_eia_mw - ok.demand_mw).abs().div(ok.demand_mw).mean() * 100
        mae = (ok.demand_forecast_eia_mw - ok.demand_mw).abs().mean()
        bias = (ok.demand_forecast_eia_mw - ok.demand_mw).mean()
        rows.append({"year": y, "hours": len(g), "mean_demand_MW": round(g.demand_mw.mean()), "peak_demand_MW": int(g.demand_mw.max()),
                     "peak_time_central": str(g.loc[i, "timestamp_central"])[:16], "EIA_DF_MAPE_%": round(mape, 2),
                     "EIA_DF_MAE_MW": round(mae), "EIA_DF_bias_MW(DF-D)": round(bias)})
    return pd.DataFrame(rows)
ym = yearly(m); y26s = yearly(y26)

# plot
d = m.set_index("timestamp_central")["demand_mw"].resample("D").mean()
fig, ax = plt.subplots(figsize=(12, 4.5)); ax.plot(d.index, d.values / 1000, lw=0.8)
ax.set_title("MISO daily mean demand, 2021-2025 (EIA-930, MW/1000) - data sanity check"); ax.set_ylabel("GW (daily mean)"); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(f"{ROOT}/notes/demand_daily.png", dpi=130)

def tbl(df): return df.to_markdown(index=False)
flagcols = ["demand_interp_flag", "forecast_interp_flag", "eia_demand_imputed_flag", "flag_demand_outlier_z3", "flag_demand_outlier_z4",
            "flag_demand_nonpositive", "flag_forecast_nonpositive", "flag_demand_hourly_jump", "flag_demand_vs_forecast_gt25pct", "flag_eia_adjusted_differs"]
fl = pd.DataFrame({"column": flagcols, "rows_flagged_2021_2025": [int(m[c].sum()) for c in flagcols], "rows_flagged_2026_ytd": [int(y26[c].sum()) for c in flagcols]})
miss = pd.DataFrame({"column": ["demand_mw", "demand_forecast_eia_mw", "demand_adjusted_eia_mw", "net_generation_mw", "total_interchange_mw"] + [f"temp_f_{s}" for s in S]})
miss["NaN_2021_2025"] = [int(m[c].isna().sum()) for c in miss.column]; miss["NaN_2026_ytd"] = [int(y26[c].isna().sum()) for c in miss.column]
wx = pd.DataFrame(st["weather"]).T.reset_index().rename(columns={"index": "station"})
wx["interp_hours_2021_2025"] = [int(m[f"temp_interp_flag_{s}"].sum()) for s in S]
wx["temp_jump_gt20F_flags_2021_2025"] = [int(m[f"temp_jump_gt20F_{s}"].sum()) for s in S]
wx = wx[["station", "isd_hours", "iem_hours", "from_isd_final", "from_iem_final", "isd_vs_iem_mean_abs_diff_F", "isd_vs_iem_max_abs_diff_F", "interpolated_hours", "still_missing_after_fill", "temp_jump_gt20F_flags_2021_2025"]]
wx["isd_vs_iem_mean_abs_diff_F"] = wx["isd_vs_iem_mean_abs_diff_F"].astype(float).round(3); wx["isd_vs_iem_max_abs_diff_F"] = wx["isd_vs_iem_max_abs_diff_F"].astype(float).round(1)
long_gaps = gaps[gaps.hours > 3]

stations_md = """| Short | ICAO | NOAA ISD station ID (USAF+WBAN) | Name | Why |
|---|---|---|---|---|
| MSP | KMSP | 72658014922 | Minneapolis-St Paul Intl AP, MN | Upper Midwest (Xcel/MN) |
| DTW | KDTW | 72537094847 | Detroit Metro Wayne County AP, MI | Michigan (DTE, Ann Arbor's utility) |
| IND | KIND | 72438093819 | Indianapolis Intl AP, IN | Indiana |
| STL | KSTL | 72434013994 | Lambert-St Louis Intl AP, MO | Missouri / Ameren |
| LIT | KLIT | 72340313963 | Little Rock Adams Field, AR | Arkansas (Entergy) |
| MSY | KMSY | 72231012916 | Louis Armstrong New Orleans Intl AP, LA | Gulf South (Entergy, hot/humid) |
| DSM | KDSM | 72546014933 | Des Moines Intl AP, IA | Iowa |

Also downloaded but NOT in the merged table (spare, raw only): Baton Rouge KBTR 72232013970. Chicago is deliberately excluded (mostly PJM, not MISO).
"""
md = f"""# MISO hourly demand + temperature: data README
Built {pd.Timestamp.now().strftime('%Y-%m-%d')} (America/Detroit). Scripts in `scripts/` (01 to 04) They do download, clean, merge, flag, and summarize ONLY. There are no lags, no model features, and no models.

## Files
- `clean/miso_hourly.parquet` / `.csv`: main table, {len(m):,} rows x {m.shape[1]} columns, Central-time dates 2021-01-01 00:00 to 2025-12-31 23:00.
- `clean/miso_hourly_2026_ytd.parquet` / `.csv`: same schema, {len(y26):,} rows, 2026-01-01 00:00 Central to {str(y26.timestamp_central.max())[:16]} Central (last hour EIA has published an actual demand for).
- `raw/`: untouched downloads. `EIA930_BALANCE_<year>_<Jan_Jun|Jul_Dec>.csv.gz` (gzipped, content unchanged; all balancing authorities), `miso_eia930_extract.csv` (MISO rows only, all EIA columns), `noaa_isd/` (per-station-year ISD), `iem_asos/` (IEM METAR archive), `isd-history.csv` (NOAA station list).
- `notes/gap_report.csv`: every run of missing hours per variable (before filling). `notes/clean_stats.json`: raw counts.
- `notes/demand_daily.png`: daily mean demand plot.

## Sources
1. EIA-930 Hourly Electric Grid Monitor, balancing authority MISO (region MIDW). Bulk six-month files, `https://www.eia.gov/electricity/gridmonitor/sixmonthfiles/EIA930_BALANCE_<year>_<Jan_Jun|Jul_Dec>.csv`. Landing page: https://www.eia.gov/electricity/gridmonitor/. The API (`https://api.eia.gov/v2/electricity/rto/region-data/`) works with DEMO_KEY but is limited to about 10 requests per hour and 5,000 rows per request, so I used the bulk files. A spot check confirmed the API and the bulk files give the same MISO value (74,011 MW at hour-end 2021-01-02 00:00 UTC).
2. NOAA Integrated Surface Database (ISD) "Global Hourly", public mirror `https://noaa-global-hourly-pds.s3.amazonaws.com/<year>/<station>.csv` (same data as NCEI https://www.ncei.noaa.gov/data/global-hourly/). Only METAR (FM-15) and SPECI (FM-16) reports; readings with QC flags 2, 3, 6, 7 (suspect/erroneous) or value 9999 are dropped.
3. Iowa Environmental Mesonet ASOS/METAR archive, `https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py`. **Why it is here:** NOAA's Global Hourly files for these stations end around **2025-08-25** (the ISD files end there; I also checked the NCEI access API for MSP and it returns nothing for Sep-Dec 2025). IEM carries the same airport METAR observations. I used it ONLY for hours with no ISD value (about 2025-08-25 onward, plus small ISD holes). Each cell records its origin in `temp_source_<STATION>`.
   - Agreement check where both sources have a value ({', '.join(f"{s}: {st['weather'][s]['isd_vs_iem_mean_abs_diff_F']:.2f}" for s in S)} mean absolute difference in F): they match closely. Rare single-observation disagreements exist (the worst is one IEM reading at Little Rock of 23F on 2021-08-11 against ISD 92F; ISD wins there since ISD has priority).

## Stations
{stations_md}
## Time handling
- `timestamp_utc` = the START of the hour (UTC). EIA labels each hour by its END; that is kept as `eia_utc_hour_end` (= timestamp_utc + 1 h). Join on `timestamp_utc`.
- `timestamp_central` = the same instant in America/Chicago (DST aware, tz-aware in parquet; text with offset like `-06:00` in the CSV).
- Source quirk: EIA's own "Local Time" column for MISO is a fixed UTC-5 all year (no DST). I ignored it (checked: offset is a constant 5 h in all {st['eia_raw_rows']:,} rows). UTC is unambiguous. Sanity check: mean demand by Central hour bottoms at 3 AM and peaks at 5 PM, as expected.
- DST: no duplicate or missing hours come from DST because the join key is UTC. Source duplicate UTC rows: {st['eia_duplicate_utc_rows']}. Missing UTC hour rows (calendar gaps): {st['eia_missing_hour_rows']}.
- Weather: each METAR report (usually at minute :51 to :53) is assigned to the nearest top of the hour, so the 23:53 report is the temperature for the 00:00 hour start. Where several reports map to one hour, the one closest to the hour is kept. Temperatures are in F (ISD tenths of C converted).

## Coverage and row counts
- EIA-930 MISO raw rows: {st['eia_raw_rows']:,} (2021-01-01 05:00 UTC hour start to a forecast-only tail on 2026-12-06). Trailing rows with no actual demand were trimmed (last actual: hour start {st['eia_last_hour_with_actual_demand_utc']} UTC).
- Main file: {len(m):,} rows = 5 years (1,826 days x 24 = 43,824). 2026 YTD file: {len(y26):,} rows.
- Weather coverage: ISD hours per station about 40.6k (2021-01-01 to about 2025-08-25); the rest from IEM. 2026 is IEM only.

## Missing and flagged (main = 2021-2025, ytd = 2026)
{tbl(miss)}

Missing hours that remain are gaps longer than 3 h (not filled). Long gaps (more than 3 h):
{tbl(long_gaps)}

Flag counts:
{tbl(fl)}

Weather per station (hours over the whole 2021 to 2026-12 span):
{tbl(wx)}

## Cleaning rules (exactly what the script does)
- Gaps of 3 or fewer consecutive hours in `demand_mw`, `demand_forecast_eia_mw` and each station temperature are linearly interpolated and flagged (`*_interp_flag`). Longer gaps stay NaN. `net_generation_mw`, `total_interchange_mw` and `demand_adjusted_eia_mw` are NOT filled.
- Non-positive demand or forecast values would be flagged and treated as missing for filling. There are none in the data.
- `demand_z_rolling_hod`: z-score of demand against a centered 31-day window of the same Central hour of day. Flags only: |z| over 3 and over 4. **Nothing is deleted**, so real heat-wave and cold-snap spikes stay. Note the window looks both backward and forward, so use this column for data checking only, not as a model input.
- EIA anomaly flags: hourly jump over 15% vs the prior hour, demand vs EIA forecast gap over 25%, EIA "Adjusted" demand different from reported demand, and EIA imputed flag.
- No flagged value was modified (except short-gap interpolation).

## Column dictionary
| Column | Meaning |
|---|---|
| timestamp_utc | Start of the hour, UTC |
| timestamp_central | Same instant, America/Chicago |
| eia_utc_hour_end | EIA's original UTC end-of-hour stamp |
| demand_mw | EIA-930 actual demand (D), MWh per hour = average MW; short gaps interpolated |
| demand_forecast_eia_mw | EIA-930 day-ahead demand forecast (DF) from MISO. This is the benchmark, NOT a model of yours |
| demand_adjusted_eia_mw | EIA's own cleaned ("Adjusted") demand; fills the {int(m[m.demand_mw.isna()].demand_adjusted_eia_mw.notna().sum())} hours where reported demand is missing. Reference only |
| net_generation_mw | EIA-930 net generation (MISO total); not filled |
| total_interchange_mw | EIA-930 total interchange (net generation minus demand, roughly; EIA sign convention, see the EIA-930 documentation); not filled |
| demand_interp_flag / forecast_interp_flag | 1 if the value was filled by short-gap interpolation |
| eia_demand_imputed_flag | 1 if EIA itself imputed this hour's demand (the raw reported value is blank) |
| demand_z_rolling_hod | Rolling z-score, see above |
| flag_demand_outlier_z3 / _z4 | 1 if abs(z) over 3 / 4 |
| flag_demand_nonpositive / flag_forecast_nonpositive | demand or forecast at or below 0 |
| flag_demand_hourly_jump | change over 15% vs the previous hour |
| flag_demand_vs_forecast_gt25pct | actual differs from EIA DF by over 25% |
| flag_eia_adjusted_differs | EIA adjusted demand differs from reported demand by over 0.5 MW |
| temp_f_<ST> | Station air temperature, F, aligned to the UTC hour start |
| temp_interp_flag_<ST> | 1 if filled by short-gap interpolation |
| temp_jump_gt20F_<ST> | 1 if the temperature changed by over 20F vs previous hour (check these; may be a bad METAR) |
| temp_source_<ST> | `isd` or `iem` (blank where the value is missing) |

## Quick sanity summary (Central-time calendar years)
EIA's day-ahead forecast (DF) vs actual demand (D). **This is EIA/MISO's own forecast accuracy, used only as a data-quality check. It is not a model of yours.** MAPE uses hours where neither value was interpolated.

2021-2025:
{tbl(ym)}

2026 so far (partial year):
{tbl(y26s)}

![daily demand](demand_daily.png)

## Known caveats
- NOAA Global Hourly ends about 2025-08-25 for these stations, so the last 4 months of 2025 (your test year!) and all of 2026 temperature come from IEM. They agree with ISD on the overlap, but say so in your report. The `temp_source_<ST>` column lets you check or run a sensitivity test.
- Temperatures are point readings at airports, not load-weighted. MISO spans 15 states; weighting by load zone is your job (peer-review point).
- MISO's footprint and members can change over time, and EIA data are preliminary and can be revised later. Check EIA notes before claiming small long-run trends.
- 24-hour holes exist in EIA demand (2024-07-01, 2025-07-24 in part). They are not filled (more than 3 h). `demand_adjusted_eia_mw` has values for those hours; decide yourself how to handle them.
- The same-day actual temperature must not be used as a feature for a next-day forecast. Use lagged or forecast temperature (your design choice).
"""
open(f"{ROOT}/notes/DATA_README.md", "w").write(md); print(ym.to_string()); print(y26s.to_string())
