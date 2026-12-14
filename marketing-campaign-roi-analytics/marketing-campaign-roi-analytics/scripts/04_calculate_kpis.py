"""
04_calculate_kpis.py
--------------------
Module 4: KPI Calculation & Cross-Validation
Calculates all 10 required marketing KPIs from the cleaned dataset using
explicit business formulas and validates exact parity against the SQLite
database results.
"""

from __future__ import annotations

import json
import os
import sqlite3
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN_CSV = os.path.join(PROJECT_ROOT, "data", "processed", "marketing_campaigns_clean.csv")
DB_PATH = os.path.join(PROJECT_ROOT, "database", "marketing_analytics.db")
KPI_JSON = os.path.join(PROJECT_ROOT, "data", "processed", "kpi_summary.json")


def compute_kpis(df: pd.DataFrame) -> dict[str, float | int]:
    total_spend = float(df["Amount_Spent"].sum())
    total_revenue = float(df["Revenue_Generated"].sum())
    total_impressions = int(df["Impressions"].sum())
    total_clicks = int(df["Clicks"].sum())
    total_leads = int(df["Leads_Generated"].sum())
    total_conversions = int(df["Conversions"].sum())
    total_budget = float(df["Marketing_Budget"].sum())

    ctr_pct = (total_clicks / total_impressions) * 100.0 if total_impressions else 0.0
    conv_rate_pct = (total_conversions / total_clicks) * 100.0 if total_clicks else 0.0
    cpc = total_spend / total_clicks if total_clicks else 0.0
    cac = total_spend / total_conversions if total_conversions else 0.0
    romi_pct = ((total_revenue - total_spend) / total_spend) * 100.0 if total_spend else 0.0
    budget_util_pct = (total_spend / total_budget) * 100.0 if total_budget else 0.0

    return {
        "Total_Marketing_Spend": round(total_spend, 2),
        "Total_Revenue": round(total_revenue, 2),
        "Total_Impressions": total_impressions,
        "Total_Clicks": total_clicks,
        "Total_Leads": total_leads,
        "Total_Conversions": total_conversions,
        "Click_Through_Rate_CTR_Pct": round(ctr_pct, 2),
        "Conversion_Rate_Pct": round(conv_rate_pct, 2),
        "Cost_Per_Click_CPC": round(cpc, 2),
        "Customer_Acquisition_Cost_CAC": round(cac, 2),
        "Return_on_Marketing_Investment_ROMI_Pct": round(romi_pct, 2),
        "Budget_Utilization_Pct": round(budget_util_pct, 2),
    }


def validate_against_sql(py_kpis: dict[str, float | int]) -> None:
    sql = """
    SELECT
        ROUND(SUM(Amount_Spent), 2) AS Total_Marketing_Spend,
        ROUND(SUM(Revenue_Generated), 2) AS Total_Revenue,
        SUM(Impressions) AS Total_Impressions,
        SUM(Clicks) AS Total_Clicks,
        SUM(Conversions) AS Total_Conversions,
        ROUND((SUM(Clicks) * 100.0) / SUM(Impressions), 2) AS Click_Through_Rate_CTR_Pct,
        ROUND((SUM(Conversions) * 100.0) / SUM(Clicks), 2) AS Conversion_Rate_Pct,
        ROUND(SUM(Amount_Spent) / SUM(Clicks), 2) AS Cost_Per_Click_CPC,
        ROUND(SUM(Amount_Spent) / SUM(Conversions), 2) AS Customer_Acquisition_Cost_CAC,
        ROUND(((SUM(Revenue_Generated) - SUM(Amount_Spent)) * 100.0) / SUM(Amount_Spent), 2) AS Return_on_Marketing_Investment_ROMI_Pct
    FROM marketing_campaigns;
    """
    with sqlite3.connect(DB_PATH) as conn:
        sql_row = pd.read_sql_query(sql, conn).iloc[0].to_dict()

    for key, sql_val in sql_row.items():
        py_val = py_kpis[key]
        assert abs(float(py_val) - float(sql_val)) < 1e-6, f"Mismatch on {key}: Python={py_val}, SQL={sql_val}"
    print("VALIDATION PASSED: All 10 KPIs match identically between Python and SQLite.")


def main() -> None:
    df = pd.read_csv(CLEAN_CSV)
    kpis = compute_kpis(df)

    print("=== MODULE 4: CORE MARKETING KPIs ===")
    for k, v in kpis.items():
        print(f"  {k}: {v:,}" if isinstance(v, int) else f"  {k}: {v:,.2f}")

    validate_against_sql(kpis)

    with open(KPI_JSON, "w", encoding="utf-8") as f:
        json.dump(kpis, f, indent=2)
    print(f"Saved KPI summary to: {KPI_JSON}")


if __name__ == "__main__":
    main()
