# UHS Dashboards

University in the High School (UHS) program dashboards, Farmingdale State College.

- **[UHS Dashboard Home](https://eafogarty.github.io/fsc/uhs/UHS_Dashboard_Home.html)**
- **[Long Island dashboard](https://eafogarty.github.io/fsc/uhs/UHS_Long_Island_Dashboard.html)**
- **[Statewide dashboard](https://eafogarty.github.io/fsc/uhs/UHS_Statewide_Dashboard.html)**

*Tip: Ctrl+click (Cmd+click on a Mac) a link to open it in a new tab.*

## Data sources

**UHS program**
- Farmingdale State College, University in the High School (UHS). https://www.farmingdale.edu/university-in-the-high-school/
  - Partnering High Schools (106 partner high schools and the courses listed for each): https://www.farmingdale.edu/university-in-the-high-school/new/new_partnersinghighschools.shtml
  - UHS Course Offerings (99 courses with titles, credits, prerequisites and gen-ed areas): https://www.farmingdale.edu/university-in-the-high-school/uhs-course-offerings.shtml
  - Registration Information (2026-27 fees: $70 per credit, $35 per credit with the income-based fee reduction): https://www.farmingdale.edu/university-in-the-high-school/registration-information.shtml
  - Accessed December 2026. Partner schools were matched to NCES schools by name.

**Schools and enrollment**
- National Center for Education Statistics (NCES), EDGE Public School Administrative Data 2024-25 (Common Core of Data, as reported by the New York State Education Department): school locations, grade 9-12 enrollment, free/reduced-price lunch. https://nces.ed.gov/opengis/rest/services/K12_School_Locations/EDGE_ADMINDATA_PUBLICSCH_2425/MapServer
- New York State Education Department, Public School Enrollment. https://www.p12.nysed.gov/irs/statistics/enroll-n-staff/

**Boundaries**
- U.S. Census Bureau, Cartographic Boundary Files 2024 (1:500,000, shoreline-clipped): school districts (unified, secondary, elementary), county subdivisions (towns), census tracts. https://www2.census.gov/geo/tiger/GENZ2024/shp/

**Census data**
- U.S. Census Bureau, Small Area Income and Poverty Estimates (SAIPE), School Districts 2024: children ages 5-17 in poverty. https://www.census.gov/data/datasets/2024/demo/saipe/2024-school-districts.html
- U.S. Census Bureau, American Community Survey 5-year estimates, 2020-2024, via the Census Data API: tables B01001 (teens age 15-17), B14002 (grade 9-12 public and private enrollment), B19013 (median household income), B15003 (adults 25+ with a bachelor's degree or higher). ACS estimates carry margins of error. https://api.census.gov/data/2024/acs/acs5

**Distances**
- Straight-line miles from Farmingdale State College, 2350 Broadhollow Road, Farmingdale, NY.

## How it's built

The dashboards are built by `build_uhs_nys_k12.py` in QGIS. Instructor observation and professional development tracking fills in from `UHS Program Tracker.xlsx`, which is shared separately and not stored here.

Prepared by Emily A. Fogarty, Department of History, Politics and Geography.
