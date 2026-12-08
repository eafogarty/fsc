"""
FSC High School Market Area - data builder for QGIS
----------------------------------------------------
Builds a GeoPackage (fsc_hs_market_area.gpkg) with:
  hs_points            NY public high schools (NCES CCD via Urban Institute API),
                       with grade 12 enrollment, region flag, miles to FSC
  districts_unified    NY unified school districts + ACS 5-year indicators
  districts_secondary  NY secondary school districts + ACS 5-year indicators
  fsc_campus           Farmingdale State College point (IPEDS directory)
  rings                10 / 20 / 30 mile straight-line rings from campus

All sources are public. Labeled as a recruitment MARKET AREA, not feeder schools.

Requirements:  pip install geopandas pandas requests
Run:           python fsc_hs_market_area.py
Outputs go to scripts/output/. Then open fsc_hs_market_area.gpkg in QGIS (drag the file into the Layers panel).

Set your Census key first:  set CENSUS_API_KEY=yourkey  (Windows)  or  export CENSUS_API_KEY=yourkey
"""

import os
import sys
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

CENSUS_KEY = os.environ.get("CENSUS_API_KEY", "")  # free key: https://api.census.gov/data/key_signup.html
STATE_FIPS = "36"

# All inputs and outputs live here (Windows / Google Drive for desktop)
BASE_DIR = Path(__file__).resolve().parent / "output"
BASE_DIR.mkdir(parents=True, exist_ok=True)
URBAN = "https://educationdata.urban.org/api/v1"
OUT_GPKG = str(BASE_DIR / "fsc_hs_market_area.gpkg")

# Long Island + NYC counties (5-digit county FIPS)
REGION = {
    "36059": "Long Island", "36103": "Long Island",
    "36047": "NYC", "36081": "NYC", "36061": "NYC", "36005": "NYC", "36085": "NYC",
}
RING_MILES = [10, 20, 30]
PROJ_CRS = "EPSG:32118"  # NAD83 / New York Long Island (meters)


# ---------------------------------------------------------------- helpers
def urban_get(path, params=None):
    """Fetch every page of an Urban Institute Education Data API endpoint."""
    url = f"{URBAN}/{path.strip('/')}/"
    rows = []
    while url:
        r = requests.get(url, params=params, timeout=120)
        r.raise_for_status()
        data = r.json()
        rows.extend(data.get("results", []))
        url = data.get("next")
        params = None  # 'next' already carries the query string
        time.sleep(0.2)
    return pd.DataFrame(rows)


def latest_year(path_template, years, params):
    """Return (year, DataFrame) for the most recent year that has data."""
    for y in years:
        try:
            df = urban_get(path_template.format(year=y), params)
            if len(df):
                print(f"  using {y}: {len(df):,} rows from {path_template.format(year=y)}")
                return y, df
        except requests.HTTPError:
            pass
    sys.exit(f"No data found for {path_template} in years {years}")


def census_acs(year, geo):
    """ACS 5-year school-district indicators for NY."""
    vars_ = {
        "B01003_001E": "total_pop",
        "B19013_001E": "median_hh_income",
        "B15003_001E": "pop_25plus",
        "B15003_022E": "bach",
        "B15003_023E": "masters",
        "B15003_024E": "prof",
        "B15003_025E": "doct",
    }
    url = f"https://api.census.gov/data/{year}/acs/acs5"
    params = {"get": "NAME," + ",".join(vars_), "for": f"{geo}:*",
              "in": f"state:{STATE_FIPS}", "key": CENSUS_KEY}
    r = requests.get(url, params=params, timeout=120)
    r.raise_for_status()
    js = r.json()
    df = pd.DataFrame(js[1:], columns=js[0]).rename(columns=vars_)
    for c in vars_.values():
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df.loc[df["median_hh_income"] < 0, "median_hh_income"] = pd.NA  # Census null codes
    df["pct_bach_plus"] = (
        (df["bach"] + df["masters"] + df["prof"] + df["doct"]) / df["pop_25plus"] * 100
    ).round(1)
    df["GEOID"] = df["state"] + df[geo]
    df["acs_year"] = f"{year - 4}-{year} ACS 5-year"
    return df.drop(columns=["bach", "masters", "prof", "doct"])


def latest_acs(geo, years=(2024, 2023, 2022)):
    for y in years:
        try:
            df = census_acs(y, geo)
            print(f"  ACS {y} 5-year, {geo}: {len(df)} districts")
            return y, df
        except requests.HTTPError:
            pass
    sys.exit(f"ACS pull failed for {geo}")


def tiger_districts(year, kind):
    """kind: 'unsd' (unified) or 'scsd' (secondary)."""
    url = (f"https://www2.census.gov/geo/tiger/TIGER{year}/{kind.upper()}/"
           f"tl_{year}_{STATE_FIPS}_{kind}.zip")
    print(f"  reading {url}")
    return gpd.read_file(url)[["GEOID", "geometry"]]


# ---------------------------------------------------------------- 1. high schools
print("1. NY public high schools (CCD directory)")
ccd_year, hs = latest_year("schools/ccd/directory/{year}", [2024, 2023, 2022],
                           {"fips": STATE_FIPS, "school_level": 3})
keep = [c for c in ["ncessch", "school_name", "leaid", "lea_name", "seasch",
                    "county_code", "city_location", "latitude", "longitude",
                    "enrollment", "charter", "school_status"] if c in hs.columns]
hs = hs[keep].copy()
hs["county_code"] = hs["county_code"].astype(str).str.zfill(5)
hs["region"] = hs["county_code"].map(REGION).fillna("Rest of NYS")
hs["ccd_year"] = ccd_year

print("   grade 12 enrollment")
try:
    g12 = urban_get(f"schools/ccd/enrollment/{ccd_year}/grade-12", {"fips": STATE_FIPS})
    for col in ("race", "sex"):
        if col in g12.columns:
            g12 = g12[g12[col] == 99]  # 99 = total
    g12 = g12.groupby("ncessch", as_index=False)["enrollment"].sum()
    hs = hs.merge(g12.rename(columns={"enrollment": "grade12_enroll"}),
                  on="ncessch", how="left")
except requests.HTTPError as e:
    print(f"   grade 12 enrollment skipped ({e})")

hs = hs.dropna(subset=["latitude", "longitude"])
hs_gdf = gpd.GeoDataFrame(hs, geometry=gpd.points_from_xy(hs.longitude, hs.latitude),
                          crs="EPSG:4326")

# ---------------------------------------------------------------- 2. campus
print("2. Farmingdale State College (IPEDS directory)")
ipeds_year, ip = latest_year("college-university/ipeds/directory/{year}",
                             [2024, 2023, 2022], {"fips": STATE_FIPS})
fsc = ip[ip["inst_name"].str.contains("Farmingdale State", case=False, na=False)]
if fsc.empty:
    sys.exit("Farmingdale State College not found in IPEDS directory")
fsc = fsc.iloc[[0]][["unitid", "inst_name", "latitude", "longitude"]]
fsc_gdf = gpd.GeoDataFrame(fsc, geometry=gpd.points_from_xy(fsc.longitude, fsc.latitude),
                           crs="EPSG:4326")
print(f"   {fsc.inst_name.iloc[0]} (unitid {fsc.unitid.iloc[0]})")

# distance + rings
campus_m = fsc_gdf.to_crs(PROJ_CRS).geometry.iloc[0]
hs_m = hs_gdf.to_crs(PROJ_CRS)
hs_gdf["miles_to_fsc"] = (hs_m.distance(campus_m) / 1609.344).round(1)
rings = gpd.GeoDataFrame(
    {"miles": RING_MILES},
    geometry=[campus_m.buffer(m * 1609.344) for m in RING_MILES],
    crs=PROJ_CRS,
).to_crs("EPSG:4326")

# ---------------------------------------------------------------- 3. districts + ACS
print("3. School districts + ACS")
layers = {}
for geo, kind, name in [("school district (unified)", "unsd", "districts_unified"),
                        ("school district (secondary)", "scsd", "districts_secondary")]:
    acs_year, acs = latest_acs(geo)
    shp = tiger_districts(acs_year, kind)
    layers[name] = shp.merge(acs, on="GEOID", how="left").to_crs("EPSG:4326")

# attach district income / education to each high school (unified districts)
hs_gdf = gpd.sjoin(
    hs_gdf,
    layers["districts_unified"][["NAME", "median_hh_income", "pct_bach_plus", "geometry"]]
    .rename(columns={"NAME": "acs_district"}),
    how="left", predicate="within",
).drop(columns="index_right")

# ---------------------------------------------------------------- 4. write
print(f"4. Writing {OUT_GPKG}")
hs_gdf.to_file(OUT_GPKG, layer="hs_points", driver="GPKG")
for name, gdf in layers.items():
    gdf.to_file(OUT_GPKG, layer=name, driver="GPKG")
fsc_gdf.to_file(OUT_GPKG, layer="fsc_campus", driver="GPKG")
rings.to_file(OUT_GPKG, layer="rings", driver="GPKG")
hs_gdf.drop(columns="geometry").to_csv(BASE_DIR / "fsc_hs_points.csv", index=False)

print(f"Done: {len(hs_gdf):,} high schools "
      f"({(hs_gdf.region == 'Long Island').sum()} Long Island, "
      f"{(hs_gdf.region == 'NYC').sum()} NYC). Open {OUT_GPKG} in QGIS.")
