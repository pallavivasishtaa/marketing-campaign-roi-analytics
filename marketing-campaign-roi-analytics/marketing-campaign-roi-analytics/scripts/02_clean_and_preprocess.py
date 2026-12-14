"""
02_clean_and_preprocess.py
--------------------------
Module 2: Data Cleaning & Preprocessing
Reads the raw marketing campaign CSV, audits data quality issues,
cleans duplicates, standardizes text/date/currency formats, handles
missing values using domain-appropriate logic, and outputs:
  1. data/processed/marketing_campaigns_clean.csv
  2. data/processed/dim_date.csv (for Power BI Star Schema)
"""

from __future__ import annotations

import os
import re
import numpy as np
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH = os.path.join(PROJECT_ROOT, "data", "raw", "marketing_campaigns_raw.csv")
CLEAN_PATH = os.path.join(PROJECT_ROOT, "data", "processed", "marketing_campaigns_clean.csv")
DIM_DATE_PATH = os.path.join(PROJECT_ROOT, "data", "processed", "dim_date.csv")


def parse_mixed_date(val: object) -> pd.Timestamp:
    """Parse dates across YYYY-MM-DD, DD/MM/YYYY, and MM-DD-YYYY formats."""
    s = str(val).strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y"):
        try:
            return pd.to_datetime(s, format=fmt)
        except ValueError:
            continue
    return pd.to_datetime(s, errors="coerce")


def clean_currency_numeric(series: pd.Series) -> pd.Series:
    """Strip currency symbols/commas and convert to float."""
    cleaned = (
        series.astype(str)
        .str.strip()
        .replace({"nan": np.nan, "None": np.nan, "": np.nan})
        .apply(lambda x: re.sub(r"[^0-9.\-]", "", x) if pd.notna(x) else np.nan)
    )
    return pd.to_numeric(cleaned, errors="coerce")


def clean_text_column(series: pd.Series) -> pd.Series:
    """Normalize whitespace and apply Title Case."""
    return (
        series.astype(str)
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .str.title()
    )


def build_dim_date(start_date: pd.Timestamp, end_date: pd.Timestamp) -> pd.DataFrame:
    """Generate a continuous Date Dimension table for Power BI time intelligence."""
    dates = pd.date_range(start=start_date, end=end_date, freq="D")
    dim_date = pd.DataFrame({"Date": dates})
    dim_date["Year"] = dim_date["Date"].dt.year
    dim_date["Quarter"] = "Q" + dim_date["Date"].dt.quarter.astype(str)
    dim_date["Month_Number"] = dim_date["Date"].dt.month
    dim_date["Month_Name"] = dim_date["Date"].dt.strftime("%b")
    dim_date["Month_Year"] = dim_date["Date"].dt.strftime("%b %Y")
    dim_date["Year_Month_Sort"] = dim_date["Date"].dt.strftime("%Y%m").astype(int)
    dim_date["Week_Number"] = dim_date["Date"].dt.isocalendar().week.astype(int)
    dim_date["Day_of_Week"] = dim_date["Date"].dt.strftime("%a")
    dim_date["Date"] = dim_date["Date"].dt.strftime("%Y-%m-%d")
    return dim_date


def main() -> None:
    if not os.path.exists(RAW_PATH):
        raise FileNotFoundError(f"Raw dataset not found at {RAW_PATH}")

    df = pd.read_csv(RAW_PATH)
    print("=== RAW DATA AUDIT ===")
    print(f"Initial rows: {len(df)}")
    print(f"Exact duplicate rows: {df.duplicated().sum()}")
    print(f"Missing values per column:\n{df.isna().sum()[df.isna().sum() > 0]}\n")

    # 1. Remove duplicate rows (exact & by Campaign_ID)
    df = df.drop_duplicates().copy()
    df = df.drop_duplicates(subset=["Campaign_ID"], keep="first").copy()

    # 2. Standardize text columns
    df["Campaign_ID"] = df["Campaign_ID"].astype(str).str.strip().str.upper()
    df["Campaign_Name"] = df["Campaign_Name"].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    df["Campaign_Type"] = clean_text_column(df["Campaign_Type"])
    df["Marketing_Channel"] = clean_text_column(df["Marketing_Channel"])

    # 3. Standardize numeric & currency columns
    float_cols = ["Marketing_Budget", "Amount_Spent", "Revenue_Generated", "Customer_Acquisition_Cost"]
    for col in float_cols:
        df[col] = clean_currency_numeric(df[col])

    int_cols = ["Impressions", "Clicks", "Leads_Generated", "Conversions"]
    for col in int_cols:
        df[col] = clean_currency_numeric(df[col])

    # 4. Parse and standardize dates
    df["Campaign_Start_Date"] = df["Campaign_Start_Date"].apply(parse_mixed_date)
    df["Campaign_End_Date"] = df["Campaign_End_Date"].apply(parse_mixed_date)

    # Validate date ordering
    invalid_dates = df[df["Campaign_End_Date"] < df["Campaign_Start_Date"]]
    if not invalid_dates.empty:
        raise ValueError(f"Found {len(invalid_dates)} campaigns where End Date < Start Date.")

    # 5. Handle missing values with domain-consistent imputation
    # 5a. Leads_Generated: impute via channel median lead-to-click ratio
    valid_leads = df.dropna(subset=["Leads_Generated"]).copy()
    valid_leads["lead_to_click"] = valid_leads["Leads_Generated"] / valid_leads["Clicks"]
    channel_lead_ratio = valid_leads.groupby("Marketing_Channel")["lead_to_click"].median()

    missing_leads_mask = df["Leads_Generated"].isna()
    for idx in df[missing_leads_mask].index:
        ch = df.loc[idx, "Marketing_Channel"]
        ratio = channel_lead_ratio.get(ch, valid_leads["lead_to_click"].median())
        df.loc[idx, "Leads_Generated"] = round(df.loc[idx, "Clicks"] * ratio)

    # 5b. Marketing_Budget: impute via channel median spend-to-budget ratio
    valid_budget = df.dropna(subset=["Marketing_Budget"]).copy()
    valid_budget["spend_ratio"] = valid_budget["Amount_Spent"] / valid_budget["Marketing_Budget"]
    channel_spend_ratio = valid_budget.groupby("Marketing_Channel")["spend_ratio"].median()

    missing_budget_mask = df["Marketing_Budget"].isna()
    for idx in df[missing_budget_mask].index:
        ch = df.loc[idx, "Marketing_Channel"]
        ratio = channel_spend_ratio.get(ch, valid_budget["spend_ratio"].median())
        df.loc[idx, "Marketing_Budget"] = round(df.loc[idx, "Amount_Spent"] / ratio, 2)

    # 5c. Customer_Acquisition_Cost: compute directly from Amount_Spent / Conversions
    missing_cac_mask = df["Customer_Acquisition_Cost"].isna()
    df.loc[missing_cac_mask, "Customer_Acquisition_Cost"] = (
        df.loc[missing_cac_mask, "Amount_Spent"] / df.loc[missing_cac_mask, "Conversions"]
    ).round(2)

    # Cast integer columns cleanly
    for col in int_cols:
        df[col] = df[col].round().astype(int)

    # Round currency columns to 2 decimal places
    for col in float_cols:
        df[col] = df[col].round(2)

    # 6. Add derived calendar & duration attributes
    df["Campaign_Duration_Days"] = (df["Campaign_End_Date"] - df["Campaign_Start_Date"]).dt.days + 1
    df["Start_Month"] = df["Campaign_Start_Date"].dt.strftime("%Y-%m")
    df["Start_Quarter"] = "Q" + df["Campaign_Start_Date"].dt.quarter.astype(str)

    # Sort deterministically by Campaign_ID
    df = df.sort_values("Campaign_ID").reset_index(drop=True)

    # Format dates as ISO YYYY-MM-DD strings before saving
    min_dt = df["Campaign_Start_Date"].min()
    max_dt = df["Campaign_End_Date"].max()
    df["Campaign_Start_Date"] = df["Campaign_Start_Date"].dt.strftime("%Y-%m-%d")
    df["Campaign_End_Date"] = df["Campaign_End_Date"].dt.strftime("%Y-%m-%d")

    os.makedirs(os.path.dirname(CLEAN_PATH), exist_ok=True)
    df.to_csv(CLEAN_PATH, index=False)

    # Build Date Dimension covering full calendar year(s) of the dataset
    dim_start = pd.Timestamp(year=min_dt.year, month=1, day=1)
    dim_end = pd.Timestamp(year=max_dt.year, month=12, day=31)
    dim_date = build_dim_date(dim_start, dim_end)
    dim_date.to_csv(DIM_DATE_PATH, index=False)

    print("=== CLEANED DATA VERIFICATION ===")
    print(f"Final clean rows: {len(df)}")
    print(f"Remaining duplicates: {df.duplicated().sum()}")
    print(f"Remaining missing values: {int(df.isna().sum().sum())}")
    print(f"Channels ({df['Marketing_Channel'].nunique()}): {sorted(df['Marketing_Channel'].unique())}")
    print(f"Campaign Types ({df['Campaign_Type'].nunique()}): {sorted(df['Campaign_Type'].unique())}")
    print(f"Saved cleaned dataset to: {CLEAN_PATH}")
    print(f"Saved date dimension ({len(dim_date)} days) to: {DIM_DATE_PATH}")


if __name__ == "__main__":
    main()
