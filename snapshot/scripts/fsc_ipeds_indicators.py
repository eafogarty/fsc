"""
FSC institutional indicators - IPEDS via the Urban Institute Education Data API
--------------------------------------------------------------------------------
Pulls Farmingdale State College and SUNY college-of-technology peers:
  ipeds_peers.csv          institutions matched (check this list first)
  ipeds_retention.csv      fall retention, recent years
  ipeds_headcount.csv      undergraduate headcount, recent years
  ipeds_grad_rates.csv     graduation rates, recent years (raw cohort rows)

No API key needed.  Requirements: pip install pandas requests
Run: python fsc_ipeds_indicators.py
Outputs go to scripts/output/.
"""

import time
from pathlib import Path

import pandas as pd
import requests

URBAN = "https://educationdata.urban.org/api/v1"
# All inputs and outputs live here (Windows / Google Drive for desktop)
BASE_DIR = Path(__file__).resolve().parent / "output"
BASE_DIR.mkdir(parents=True, exist_ok=True)
YEARS = list(range(2024, 2014, -1))  # newest first; empty years are skipped

# Name fragments as they appear in IPEDS - check ipeds_peers.csv after running
PEERS = [
    "Farmingdale State",
    "Technology at Alfred",
    "Technology at Canton",
    "Technology at Delhi",
    "Cobleskill",
    "Morrisville",
    "Polytechnic Institute",
]


def urban_get(path, params=None):
    url = f"{URBAN}/{path.strip('/')}/"
    rows = []
    while url:
        r = requests.get(url, params=params, timeout=120)
        r.raise_for_status()
        data = r.json()
        rows.extend(data.get("results", []))
        url = data.get("next")
        params = None
        time.sleep(0.2)
    return pd.DataFrame(rows)


def pull(topic_path, unitids, label, max_years=6):
    frames = []
    for y in YEARS:
        try:
            df = urban_get(topic_path.format(year=y),
                           {"unitid": ",".join(str(u) for u in unitids)})
        except requests.HTTPError:
            continue
        if len(df):
            frames.append(df)
            print(f"  {label}: {y} ({len(df)} rows)")
        if len(frames) == max_years:
            break
    if not frames:
        print(f"  {label}: no data returned - endpoint may have changed")
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


print("1. Matching institutions in the IPEDS directory")
directory = None
for y in YEARS:
    try:
        directory = urban_get(f"college-university/ipeds/directory/{y}", {"fips": 36})
        if len(directory):
            print(f"  directory year {y}")
            break
    except requests.HTTPError:
        continue

pattern = "|".join(PEERS)
peers = directory[directory["inst_name"].str.contains(pattern, case=False, na=False)]
peers = peers[["unitid", "inst_name", "city"]].drop_duplicates("unitid")
peers.to_csv(BASE_DIR / "ipeds_peers.csv", index=False)
print(peers.to_string(index=False))
ids = peers["unitid"].tolist()
names = peers.set_index("unitid")["inst_name"]

print("2. Pulling indicators")
outputs = {
    "ipeds_retention.csv": pull("college-university/ipeds/fall-retention/{year}",
                                ids, "fall retention"),
    "ipeds_headcount.csv": pull("college-university/ipeds/enrollment-headcount/{year}/undergraduate",
                                ids, "undergraduate headcount"),
    "ipeds_grad_rates.csv": pull("college-university/ipeds/grad-rates/{year}",
                                 ids, "graduation rates"),
}
for fname, df in outputs.items():
    if len(df):
        df.insert(1, "inst_name", df["unitid"].map(names))
        df.to_csv(BASE_DIR / fname, index=False)
        print(f"  wrote {fname}")

print("Done. Send me the CSVs and I'll shape them into the indicator panel.")
