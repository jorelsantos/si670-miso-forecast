"""Data prep
Step 1: download EIA-930 bulk 'BALANCE' six-month CSVs (all balancing authorities) and
extract the MISO rows into raw/miso_eia930_extract.csv. Raw downloads are kept unchanged.
Why bulk CSV and not the API: the API DEMO_KEY is limited to ~10 requests/hour and 5000 rows/request.
No modeling, no features.
"""
import os, subprocess, pandas as pd
RAW = os.path.join(os.path.dirname(__file__), "..", "raw")
BASE = "https://www.eia.gov/electricity/gridmonitor/sixmonthfiles/"
frames = []
for y in range(2021, 2027):
    for h in ("Jan_Jun", "Jul_Dec"):
        f = f"EIA930_BALANCE_{y}_{h}.csv"
        p = os.path.join(RAW, f)
        if not (os.path.exists(p) or os.path.exists(p + ".gz")):
            subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", "-o", p, BASE + f], check=True)
        src = p if os.path.exists(p) else p + ".gz"
        df = pd.read_csv(src, dtype={"Balancing Authority": str}, low_memory=False)
        m = df[df["Balancing Authority"] == "MISO"].copy()
        m["source_file"] = f
        frames.append(m)
out = pd.concat(frames, ignore_index=True)
out.to_csv(os.path.join(RAW, "miso_eia930_extract.csv"), index=False)
print(out.shape)
