"""
Turns the raw pulls in scripts/output/ into the tidy files the page reads in data/.

Run after fsc_ipeds_indicators.py and fsc_hs_market_area.py:
    python prep_data.py

data/fsc_accreditation_events.csv is not produced here: it was compiled by hand
from Farmingdale's public documents, and each row carries its source URL.
"""

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "output"
OUT = HERE.parent / "data"

# SUNY colleges of technology (IPEDS unitid -> short name).
# The name search in fsc_ipeds_indicators.py also matches Rensselaer Polytechnic
# Institute (unitid 194824), a private university, so it is left out here.
PEERS = {196006: "Alfred", 196015: "Canton", 196024: "Delhi", 196033: "Cobleskill",
         196042: "Farmingdale", 196051: "Morrisville", 196112: "SUNY Poly"}
TOTAL = 99  # Urban Institute code for "all" in race / sex columns
COUNTIES = {"36059": "Nassau", "36103": "Suffolk", "36047": "Kings (Brooklyn)",
            "36081": "Queens", "36061": "New York (Manhattan)", "36005": "Bronx",
            "36085": "Richmond (Staten Island)"}

names = pd.read_csv(RAW / "ipeds_peers.csv").set_index("unitid")["inst_name"]

# Retention: full-time first-time students only (ftpt == 1)
r = pd.read_csv(RAW / "ipeds_retention.csv")
r = r[r.unitid.isin(PEERS) & (r.ftpt == 1)]
pd.DataFrame({
    "college": r.unitid.map(PEERS), "institution": r.unitid.map(names), "unitid": r.unitid,
    "year": r.year, "retention_pct": (r.retention_rate * 100).round(0).astype(int),
    "returned": r.returning_students, "cohort": r.prev_cohort_adj,
}).sort_values(["college", "year"]).to_csv(OUT / "ipeds_retention_ft.csv", index=False)

# Graduation: bachelor's-seeking subcohort (1), all races and sexes
g = pd.read_csv(RAW / "ipeds_grad_rates.csv")
g = g[g.unitid.isin(PEERS) & (g.race == TOTAL) & (g.sex == TOTAL) & (g.subcohort == 1)]
pd.DataFrame({
    "college": g.unitid.map(PEERS), "institution": g.unitid.map(names), "unitid": g.unitid,
    "data_year": g.year, "cohort_year": g.cohort_year,
    "grad_rate_150_pct": (g.completion_rate_150pct * 100).round(0).astype(int),
    "completers_150": g.completers_150pct, "adjusted_cohort": g.cohort_adj_150pct,
}).sort_values(["college", "cohort_year"]).to_csv(OUT / "ipeds_bachelors_grad_rate.csv", index=False)

# 12-month unduplicated undergraduate headcount, all races and sexes
h = pd.read_csv(RAW / "ipeds_headcount.csv")
h = h[h.unitid.isin(PEERS) & (h.race == TOTAL) & (h.sex == TOTAL)]
pd.DataFrame({
    "college": h.unitid.map(PEERS), "institution": h.unitid.map(names), "unitid": h.unitid,
    "year": h.year, "headcount_12mo": h.headcount,
}).sort_values(["college", "year"]).to_csv(OUT / "ipeds_ug_headcount_12mo.csv", index=False)

# High schools
hs = pd.read_csv(RAW / "fsc_hs_points.csv")
pd.DataFrame({
    "ncessch": hs.ncessch.astype(str), "school": hs.school_name.str.title(),
    "district": hs.lea_name.str.title(), "city": hs.city_location.str.title(),
    "county": hs.county_code.astype(str).str.zfill(5).map(COUNTIES).fillna(""),
    "region": hs.region, "lat": hs.latitude.round(5), "lon": hs.longitude.round(5),
    "grade12": hs.grade12_enroll, "miles_to_fsc": hs.miles_to_fsc, "charter": hs.charter,
    "district_median_income": hs.median_hh_income, "district_pct_bach_plus": hs.pct_bach_plus,
    "ccd_year": hs.ccd_year,
}).to_csv(OUT / "ny_public_high_schools.csv", index=False)

print("Wrote tidy files to", OUT)
