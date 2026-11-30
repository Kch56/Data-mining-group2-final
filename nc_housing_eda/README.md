# NC housing instability: predicting eviction filings with Census data

Final project for Kyle Hampton, Krishi Bhogadi, Dharm Patel, Jack Chenault, and Stephen Dillon.

**Start with `main.ipynb`.** It holds the whole project: the research question, the data decisions, all four models (linear regression, random forest, logistic regression, SARIMA), the comparison, and our findings. It only reads files that are already built, so Restart & Run All takes about a minute.

## Pipeline

| Step | File | What it does |
|---|---|---|
| 1 | `rebuild_tables.py` | Pulls monthly eviction filings (CVM/SUME) out of the NC court workbooks into `data/processed/`. Takes several minutes. |
| 2 | `01_extract_nc_acs.ipynb` | Downloads the Census ACS tables into `data/raw/` (needs a Census API key). |
| 3 | `02_clean_nc_acs.ipynb` | Cleans the ACS tables into county and tract panels in `data/clean/`. |
| 4 | `nc_eviction_foreclosure_eda.ipynb` | Full exploratory analysis of the eviction and foreclosure data. |
| 5 | `main.ipynb` | Merges everything, builds and compares the models, and writes up the findings. |

You only need to rerun steps 1 to 3 if the raw data changes. Keep the raw files unchanged.

## Folder layout

All paths are relative to this folder. Run the notebooks from here.

- `data/raw/civil/`, `data/raw/foreclosure/`: untouched NC court downloads (read by `rebuild_tables.py`).
- `data/raw/acs5_*.csv`, `data/raw/meta/`, `data/raw/geo/`, `data/raw/manifest.json`: ACS downloads written by `01_extract_nc_acs.ipynb`.
- `data/clean/`: ACS county/tract panels and the 2010→2020 tract crosswalk written by `02_clean_nc_acs.ipynb`.
- `data/processed/`: eviction/foreclosure tables written by `rebuild_tables.py`, plus `model_test_results.csv` written by `main.ipynb`.
- `data/external/wake_snapshots/`: Wake County snapshot files. They are JSON, so load them with `json.load(open(path, encoding="utf-8-sig"))`.
- `figures/`: EDA figures (`01_` to `08_`) and the main notebook's figures (`main_01_` to `main_07_`).

## Environment

Python 3 with pandas, numpy, matplotlib, scikit-learn, scipy, statsmodels, openpyxl, and xlrd (needed for the old `.xls` workbooks in `rebuild_tables.py`). Everything except xlrd comes with Anaconda.

## Things to know about the data

- **eCourts change.** Starting in FY2023, the court files count "subsequent issues" (later filings on an existing case) in the monthly totals as counties switch to eCourts. `main.ipynb` scales each month by that county-year's initial-issue share. Raw counts from 2023 on overstate new eviction cases.
- Each eviction row is a county-month count of filings. Filings show a threatened eviction, not an actual move.
- Annual court results are activity counts, not linked outcomes for that year's filings. Foreclosures include home and business cases. Earlier foreclosure releases overlap with the 2025 workbook and are deliberately not appended.

## Official sources

- https://www.nccourts.gov/documents/publications/civil-issue-filingsorder-results
- https://www.nccourts.gov/documents/publications/foreclosure-filings
- U.S. Census Bureau ACS 5-year estimates (2010–2014, 2015–2019, 2020–2024) via the Census API
