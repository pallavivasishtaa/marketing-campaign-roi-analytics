# System Architecture & Data Model

## 1. End-to-End Analytics Pipeline

The solution follows a modular, four-stage Business Intelligence (BI) pipeline that transforms raw marketing campaign logs into executive-ready Power BI dashboards.

```mermaid
flowchart LR
    A["Raw CSV Data<br/>(125 rows, uncleaned)"] --> B["Python Preprocessing<br/>(Pandas & NumPy)"]
    B --> C["Cleaned Datasets<br/>(120 campaigns + dim_date)"]
    C --> D["SQLite Database<br/>(schema.sql & SQL Queries)"]
    C --> E["Power BI Desktop<br/>(Star Schema + DAX)"]
    D --> F["KPI Cross-Validation<br/>(Python vs. SQL Parity)"]
    E --> G["5-Page Interactive<br/>Executive Dashboard"]
```

### Layer Responsibilities
1. **Data Collection (`data/raw/`)**: Stores the raw CSV export (`marketing_campaigns_raw.csv`, 125 records including duplicates and formatting anomalies).
2. **Data Cleaning & Preprocessing (`scripts/02_clean_and_preprocess.py`)**: Deduplicates records, normalizes dates (`YYYY-MM-DD`), strips currency symbols, standardizes text casing, imputes missing values using channel-level medians, and generates `dim_date.csv`.
3. **SQL Analytics Layer (`database/`)**: Loads cleaned data into SQLite (`marketing_analytics.db`), enforces referential integrity and `CHECK` constraints, exposes `vw_campaign_kpis`, and executes 7 business intelligence queries.
4. **KPI Validation (`scripts/04_calculate_kpis.py`)**: Independently computes all 10 core KPIs in Python and asserts exact numerical parity with SQLite.
5. **Presentation Layer (`powerbi/`)**: Imports `marketing_campaigns_clean.csv` and `dim_date.csv` into Power BI Desktop using a Star Schema, custom theme (`powerbi_theme.json`), and centralized `_Measures` DAX table (`dax_measures.dax`).

---

## 2. Power BI & SQL Star Schema

```mermaid
erDiagram
    dim_date ||--o{ marketing_campaigns : "Campaign_Start_Date"
    dim_date {
        TEXT Date PK
        INTEGER Year
        TEXT Quarter
        INTEGER Month_Number
        TEXT Month_Name
        TEXT Month_Year
        INTEGER Year_Month_Sort
        INTEGER Week_Number
        TEXT Day_of_Week
    }
    marketing_campaigns {
        TEXT Campaign_ID PK
        TEXT Campaign_Name
        TEXT Campaign_Type
        TEXT Marketing_Channel
        TEXT Campaign_Start_Date FK
        TEXT Campaign_End_Date
        REAL Marketing_Budget
        REAL Amount_Spent
        INTEGER Impressions
        INTEGER Clicks
        INTEGER Leads_Generated
        INTEGER Conversions
        REAL Revenue_Generated
        REAL Customer_Acquisition_Cost
        INTEGER Campaign_Duration_Days
        TEXT Start_Month
        TEXT Start_Quarter
    }
```
