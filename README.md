# FSC Institutional Snapshot

An independent snapshot of Farmingdale State College built only from public data:
first-year retention and bachelor's graduation rates compared with the other SUNY
colleges of technology, 12-month undergraduate headcount, the accreditation record,
and the public high school market area around campus.

**This is a portfolio project by Emily A. Fogarty, Ph.D. It is not an official
Farmingdale State College report.**

Live page: <https://eafogarty.github.io/fsc/snapshot/>

## What is in this folder

| Path | What it is |
| --- | --- |
| `index.html` | The page. It loads the CSV files below and computes every figure in the browser. |
| `data/ipeds_retention_ft.csv` | Full-time first-time retention, SUNY colleges of technology, 2019-2024 |
| `data/ipeds_bachelors_grad_rate.csv` | Bachelor's-seeking 150% graduation rates, fall 2013-2018 entering cohorts |
| `data/ipeds_ug_headcount_12mo.csv` | 12-month unduplicated undergraduate headcount, 2019-2024 |
| `data/ny_public_high_schools.csv` | NY public high schools: grade 12 enrollment, miles to campus, district ACS education and income |
| `data/fsc_accreditation_events.csv` | Accreditation events compiled by hand; every row has its `source_url` |
| `scripts/fsc_ipeds_indicators.py` | Pulls the IPEDS files from the Urban Institute Education Data API |
| `scripts/fsc_hs_market_area.py` | Pulls CCD schools, ACS district data and TIGER boundaries; writes a GeoPackage for QGIS |
| `scripts/prep_data.py` | Turns the raw pulls into the tidy files in `data/` |

## Sources

### Federal data (pulled December 2026)

- **IPEDS** (retention, graduation rates, 12-month enrollment, institution directory), through the
  [Urban Institute Education Data Portal API](https://educationdata.urban.org/documentation/):
  - `https://educationdata.urban.org/api/v1/college-university/ipeds/fall-retention/{year}/`
  - `https://educationdata.urban.org/api/v1/college-university/ipeds/grad-rates/{year}/`
  - `https://educationdata.urban.org/api/v1/college-university/ipeds/enrollment-headcount/{year}/undergraduate/`
  - `https://educationdata.urban.org/api/v1/college-university/ipeds/directory/{year}/`
  - Original source: [NCES IPEDS](https://nces.ed.gov/ipeds/). Check Farmingdale's figures in
    [College Navigator, unit ID 196042](https://nces.ed.gov/collegenavigator/?id=196042).
- **NCES Common Core of Data** (high schools, grade 12 enrollment), same API:
  - `https://educationdata.urban.org/api/v1/schools/ccd/directory/2024/?fips=36&school_level=3`
  - `https://educationdata.urban.org/api/v1/schools/ccd/enrollment/2024/grade-12/?fips=36`
- **U.S. Census Bureau ACS 5-year estimates** for unified school districts:
  `https://api.census.gov/data/{year}/acs/acs5` with tables B01003 (population),
  B19013 (median household income) and B15003 (educational attainment). The script uses the
  most recent ACS year the API returns.
- **TIGER/Line school district boundaries**:
  `https://www2.census.gov/geo/tiger/TIGER{year}/UNSD/tl_{year}_36_unsd.zip` (and `SCSD`).

### Farmingdale State College public documents

- [Accreditation and Professional Licensure Disclosures](https://www.farmingdale.edu/accreditation/index.shtml): MSCHE status; ABET (Architectural Engineering Technology, since October 1, 2005)
- [Student Right to Know Act page](https://farmingdale.edu/institutional-research/studentoutcomes/student_right_to_know_act.shtml): reaffirmed December 2, 2021; next self-study 2028-29
- [MSCHE Statement of Accreditation Status, 2012 printing](https://www.farmingdale.edu/provost/pdf/statement_of_accreditation_old.pdf): June 23, 2011 action
- [MSCHE letter and Statement of Accreditation Status, November 2016](https://www.farmingdale.edu/provost/pdf/middle_states_old.pdf): Periodic Review Report accepted and commended
- [College Council minutes, September 30, 2020](https://www.farmingdale.edu/college-council/pdf/ccminutes9.30.20.docx.pdf): evaluation team visit April 18-21, 2021
- [College Council minutes, April 13, 2022](https://www.farmingdale.edu/college-council/pdf/ccminutes4-13-22.pdf): full accreditation with no recommendations
- [Annual Report to SUNY, 2020-21](https://www.farmingdale.edu/president/presidents-reports-and-convocation/pdf/fsc-annual-report-2020-21.pdf): completion of the 2021 reaccreditation
- [Campus email, August 18, 2026](https://www.farmingdale.edu/emails/sean-lane/2026/2026-08-18-msche-accred-self-study-draft.shtml): site review scheduled for spring 2029
- [Campus email, April 13, 2026](https://www.farmingdale.edu/emails/sean-lane/2026/2026-04-13_msche-group-volunteers.shtml): self-study timeline through December 2028
- [AACSB accreditation announcement, April 22, 2025](https://www.farmingdale.edu/business/accreditations/aacsb-accreditation.shtml)
- [NACEP certificate, University in the High School, April 15, 2020](https://www.farmingdale.edu/accreditation/pdf/nacep-certification.pdf)

## Definitions and caveats

- Peers are the SUNY colleges of technology in IPEDS: Alfred, Canton, Cobleskill, Delhi,
  Farmingdale, Morrisville and SUNY Polytechnic Institute. The IPEDS name search also matched
  Rensselaer Polytechnic Institute, a private university, which is excluded. SUNY Poly has no
  bachelor's graduation-rate rows in this pull.
- Retention is the IPEDS full-time first-time rate for the fall shown. Graduation rates are
  150%-of-normal-time (six-year) rates for bachelor's-seeking students, by entering cohort.
- The 12-month headcount is unduplicated over a year and counts all undergraduates, degree-seeking
  or not. Farmingdale's count rises 66% from 2021 to 2022; a change in who was counted should be
  ruled out before reading it as growth.
- The map shows the recruitment market, not where Farmingdale students come from, which would
  require student records. Distances are straight-line miles from the IPEDS campus point.
- New York City is a single school district in the ACS, so every NYC school carries the citywide
  value. Schools in Long Island's separate high school districts have no unified-district match.
- Accreditation dates come from the documents above as published. The NACEP term shown is the one
  printed on the 2020 certificate.

## Reproduce

```
pip install geopandas pandas requests
cd scripts
set CENSUS_API_KEY=your_key          # Windows; on Mac/Linux: export CENSUS_API_KEY=your_key
python fsc_ipeds_indicators.py
python fsc_hs_market_area.py
python prep_data.py
```

A free Census key is available at <https://api.census.gov/data/key_signup.html>.
Never commit a key to this repository.
