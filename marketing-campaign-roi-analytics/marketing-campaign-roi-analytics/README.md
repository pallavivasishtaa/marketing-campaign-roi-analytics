# Marketing Campaign Performance and ROI Analysis using Power BI

An end-to-end **Data Analytics & Business Intelligence** project (MCA Academic & Data Analyst Portfolio) that transforms raw multi-channel marketing campaign data into actionable ROI insights using **Python**, **SQL (SQLite)**, **Power BI**, and **DAX**.

> **Dataset Transparency:** All campaign records in `data/raw/marketing_campaigns_raw.csv` are **synthetically generated** (`scripts/01_generate_raw_dataset.py`, `SEED = 42`) to simulate 120 realistic marketing campaigns across 6 channels in 2025.

---

## Project Architecture

1. **Module 1 — Data Collection:** Raw CSV dataset (`125` rows, `14` columns) with realistic formatting anomalies, duplicates, and missing values.
2. **Module 2 — Data Cleaning (`scripts/02_clean_and_preprocess.py`):** Deduplication, date standardization (`YYYY-MM-DD`), currency parsing, channel-median imputation, and Star Schema `dim_date.csv` generation.
3. **Module 3 — SQL Analysis (`database/schema.sql`, `database/analysis_queries.sql`):** Relational SQLite database (`marketing_analytics.db`), analytical view `vw_campaign_kpis`, and 7 business queries.
4. **Module 4 — KPI Calculation & Validation (`scripts/04_calculate_kpis.py`):** Computes all 10 core marketing KPIs and asserts exact numerical parity between Python and SQLite.
5. **Module 5 — Power BI Dashboard (`powerbi/`):** Custom JSON theme, full DAX measure library (`dax_measures.dax`), and step-by-step build guide (`POWERBI_BUILD_GUIDE.md`) for all 5 interactive dashboard pages.

---

## Folder Structure

```text
marketing-campaign-roi-analytics/
├── data/
│   ├── raw/
│   │   └── marketing_campaigns_raw.csv
│   └── processed/
│       ├── marketing_campaigns_clean.csv
│       ├── dim_date.csv
│       └── kpi_summary.json
├── database/
│   ├── marketing_analytics.db
│   ├── schema.sql
│   └── analysis_queries.sql
├── scripts/
│   ├── 01_generate_raw_dataset.py
│   ├── 02_clean_and_preprocess.py
│   ├── 03_setup_and_query_sql.py
│   └── 04_calculate_kpis.py
├── powerbi/
│   ├── dax_measures.dax
│   ├── powerbi_theme.json
│   └── POWERBI_BUILD_GUIDE.md
├── docs/
│   ├── ARCHITECTURE.md
│   ├── INSIGHTS_AND_RECOMMENDATIONS.md
│   └── PROJECT_DOCUMENTATION.md
├── screenshots/
│   └── README.md
└── README.md
```

---

## Quick Start (Reproduce Pipeline)

**Prerequisites:** Python 3.10+ with `pandas` and `numpy` (`sqlite3` is included in Python's standard library).

```bash
# 1. Generate raw synthetic dataset (optional, already included)
python scripts/01_generate_raw_dataset.py

# 2. Clean and preprocess data + build dim_date.csv
python scripts/02_clean_and_preprocess.py

# 3. Build SQLite database and execute all 7 analytical SQL queries
python scripts/03_setup_and_query_sql.py

# 4. Calculate and cross-validate all 10 core KPIs
python scripts/04_calculate_kpis.py
```

### Building the Power BI Dashboard (`.pbix`)
Power BI Desktop is a Windows GUI application. Follow [powerbi/POWERBI_BUILD_GUIDE.md](powerbi/POWERBI_BUILD_GUIDE.md) to import `marketing_campaigns_clean.csv` and `dim_date.csv`, apply `powerbi/powerbi_theme.json`, add the DAX measures from `powerbi/dax_measures.dax`, and build the 5 interactive pages.

---

## Key Verified Results

- **Total Spend:** \$1,159,858.61 (91.92% budget utilization) | **Total Revenue:** \$12,857,352.08 | **Overall ROMI:** `1,008.53%`
- **CTR:** `2.34%` | **Conversion Rate:** `4.96%` | **CPC:** \$0.65 | **CAC:** \$13.02
- **Top Channel by ROMI:** `Email Marketing` (`1,817.05%` ROMI, `\$7.22` CAC)
- **Top Channel by Revenue:** `Paid Search` (\$3,934,962.80 revenue, `1,575.37%` ROMI)
- **Underperforming Channel:** `Display Ads` (`236.83%` ROMI, `\$32.21` CAC, including all 3 loss-making campaigns)

See [docs/INSIGHTS_AND_RECOMMENDATIONS.md](docs/INSIGHTS_AND_RECOMMENDATIONS.md) for the full analysis and budget reallocation recommendations.
