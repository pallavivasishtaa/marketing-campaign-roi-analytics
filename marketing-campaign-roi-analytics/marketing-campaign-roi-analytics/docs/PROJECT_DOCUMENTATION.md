# Project Documentation
## Marketing Campaign Performance and ROI Analysis using Power BI

**Academic Level:** Master of Computer Applications (MCA)  
**Team Size:** 2 Students  
**Technology Stack:** Python (Pandas, NumPy), SQLite (SQL), Microsoft Power BI, DAX, CSV  

---

## 1. Abstract & Project Objective

Modern organizations invest heavily across multiple digital marketing channels—such as Paid Search, Social Media, Email Marketing, Content Marketing, Influencer Marketing, and Display Ads. Without centralized analytics, decision-makers struggle to evaluate which campaigns drive profitable customer acquisition versus which drain marketing budgets.

This project implements an end-to-end **Marketing Campaign Performance and ROI Analytics** solution that:
1. Collects and audits raw campaign data.
2. Cleans and standardizes the dataset using Python (`Pandas`, `NumPy`).
3. Models and queries campaign performance in a relational SQLite database (`SQL`).
4. Computes and cross-validates 10 industry-standard marketing KPIs.
5. Prepares a 5-page interactive Power BI dashboard using `DAX` and a Star Schema data model.

---

## 2. Dataset Specification (Synthetic Data Notice)

> **Transparency Notice:** The dataset used in this project (`data/raw/marketing_campaigns_raw.csv`) is **synthetically generated** via `scripts/01_generate_raw_dataset.py` (with a fixed random seed `42` for full reproducibility) to simulate realistic B2C/B2B multi-channel marketing operations across January–December 2025. It is not real proprietary company data.

### Data Dictionary (14 Core Fields + 3 Derived Fields)

| Column Name | Data Type | Description |
| :--- | :--- | :--- |
| `Campaign_ID` | String (PK) | Unique campaign identifier (`CMP-2025-001` to `CMP-2025-120`) |
| `Campaign_Name` | String | Descriptive campaign name |
| `Campaign_Type` | String | Category (`Brand Awareness`, `Lead Generation`, `Product Launch`, `Retargeting`, `Seasonal Promotion`) |
| `Marketing_Channel` | String | Channel (`Email Marketing`, `Paid Search`, `Social Media`, `Content Marketing`, `Influencer Marketing`, `Display Ads`) |
| `Campaign_Start_Date` | Date | Campaign launch date (`YYYY-MM-DD`) |
| `Campaign_End_Date` | Date | Campaign completion date (`YYYY-MM-DD`) |
| `Marketing_Budget` | Decimal | Allocated budget (USD) |
| `Amount_Spent` | Decimal | Actual expenditure incurred (USD) |
| `Impressions` | Integer | Total ad views/impressions |
| `Clicks` | Integer | Total user clicks |
| `Leads_Generated` | Integer | Qualified leads captured |
| `Conversions` | Integer | Completed customer conversions/purchases |
| `Revenue_Generated` | Decimal | Total attributed revenue (USD) |
| `Customer_Acquisition_Cost` | Decimal | Spend per conversion (USD) |
| `Campaign_Duration_Days` | Integer | Derived duration (`End - Start + 1`) |
| `Start_Month` | String | Derived `YYYY-MM` for monthly grouping |
| `Start_Quarter` | String | Derived `Q1`–`Q4` |

---

## 3. Module-by-Module Implementation

### Module 1: Data Collection
- Raw dataset (`125` rows, `14` columns) stored in `data/raw/marketing_campaigns_raw.csv`.
- Intentionally includes realistic data defects: `5` exact duplicate rows, `8` missing values across `Marketing_Budget` (2), `Leads_Generated` (3), and `Customer_Acquisition_Cost` (3), mixed date formats (`YYYY-MM-DD`, `DD/MM/YYYY`, `MM-DD-YYYY`), currency symbols (`$12,500.00`), and inconsistent text casing/whitespace.

### Module 2: Data Cleaning (`scripts/02_clean_and_preprocess.py`)
1. **Deduplication:** Drops exact and `Campaign_ID`-level duplicates (`125` -> `120` unique campaigns).
2. **Text Standardization:** Trims whitespace and normalizes `Marketing_Channel` and `Campaign_Type` to Title Case.
3. **Numeric Sanitization:** Strips `$` and `,` characters and casts columns to `float` / `int`.
4. **Date Parsing:** Converts mixed date strings into ISO `YYYY-MM-DD` and validates `Campaign_End_Date >= Campaign_Start_Date`.
5. **Domain-Consistent Imputation:**
   - `Leads_Generated`: Imputed using channel-specific median `Leads / Clicks` ratio.
   - `Marketing_Budget`: Imputed using channel-specific median `Amount_Spent / Marketing_Budget` ratio.
   - `Customer_Acquisition_Cost`: Computed directly as `Amount_Spent / Conversions`.
6. **Star Schema Date Dimension:** Generates `data/processed/dim_date.csv` (`730` days across 2025–2026).

### Module 3: SQL Analysis (`database/schema.sql` & `database/analysis_queries.sql`)
- Creates `dim_date` and `marketing_campaigns` tables in SQLite (`database/marketing_analytics.db`) with primary/foreign keys, `CHECK` constraints, and indexes.
- Defines analytical view `vw_campaign_kpis` and 7 SQL queries covering executive KPIs, channel rankings, campaign types, monthly trends, top/bottom 10 campaigns, and profitability tiers.

### Module 4: KPI Calculation & Formulas (`scripts/04_calculate_kpis.py`)

| KPI | Formula | Computed Value |
| :--- | :--- | ---: |
| **Total Marketing Spend** | $\sum \text{Amount\_Spent}$ | \$1,159,858.61 |
| **Total Revenue** | $\sum \text{Revenue\_Generated}$ | \$12,857,352.08 |
| **Total Impressions** | $\sum \text{Impressions}$ | 76,745,486 |
| **Total Clicks** | $\sum \text{Clicks}$ | 1,797,672 |
| **Total Conversions** | $\sum \text{Conversions}$ | 89,078 |
| **Click-Through Rate (CTR)** | $(\text{Total Clicks} / \text{Total Impressions}) \times 100$ | 2.34% |
| **Conversion Rate** | $(\text{Total Conversions} / \text{Total Clicks}) \times 100$ | 4.96% |
| **Cost Per Click (CPC)** | $\text{Total Spend} / \text{Total Clicks}$ | \$0.65 |
| **Customer Acquisition Cost (CAC)** | $\text{Total Spend} / \text{Total Conversions}$ | \$13.02 |
| **Return on Marketing Investment (ROMI)** | $((\text{Total Revenue} - \text{Total Spend}) / \text{Total Spend}) \times 100$ | 1,008.53% |

All 10 KPIs are cross-checked programmatically in `04_calculate_kpis.py` and match SQLite Query 1 identically.

### Module 5: Power BI Dashboard (`powerbi/`)
- **Data Model:** Star Schema (`dim_date` 1 -> `*` `marketing_campaigns`).
- **DAX Measures:** Centralized in `_Measures` (`powerbi/dax_measures.dax`) using `DIVIDE()` for safe zero-division handling.
- **5 Dashboard Pages:**
  1. Executive Overview
  2. Campaign Performance
  3. Channel Performance
  4. Customer Acquisition Analysis
  5. ROI Analysis
- **Interactive Slicers:** `Date`, `Campaign_Name`, `Marketing_Channel`, `Campaign_Type`.
- Detailed build instructions are provided in [POWERBI_BUILD_GUIDE.md](../powerbi/POWERBI_BUILD_GUIDE.md).

---

## 4. Conclusion

By combining Python for automated data hygiene, SQL for structured relational querying, and Power BI + DAX for interactive executive reporting, this project demonstrates how organizations can move from fragmented campaign spreadsheets to actionable ROI-driven budget allocation.
