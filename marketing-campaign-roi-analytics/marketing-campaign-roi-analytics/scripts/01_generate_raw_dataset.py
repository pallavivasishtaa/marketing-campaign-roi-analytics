"""
01_generate_raw_dataset.py
--------------------------
Generates a realistic SYNTHETIC marketing campaign dataset (120 unique campaigns
across Jan 2025 - Dec 2025) and intentionally injects common real-world data
quality issues (missing values, duplicates, inconsistent date formats, extra
whitespace/casing, and currency formatting) for Module 2: Data Cleaning.

NOTE: All records are synthetically generated for academic and portfolio
demonstration purposes.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

SEED = 42
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_OUTPUT_PATH = os.path.join(PROJECT_ROOT, "data", "raw", "marketing_campaigns_raw.csv")


CHANNEL_PROFILES = {
    "Email Marketing": {
        "budget_range": (2500, 9000),
        "impr_per_dollar": (18, 30),
        "ctr_range": (0.045, 0.085),
        "lead_rate_range": (0.18, 0.30),
        "conv_rate_from_click": (0.065, 0.120),
        "aov_range": (95, 175),
    },
    "Paid Search": {
        "budget_range": (6000, 22000),
        "impr_per_dollar": (22, 40),
        "ctr_range": (0.032, 0.060),
        "lead_rate_range": (0.15, 0.26),
        "conv_rate_from_click": (0.050, 0.095),
        "aov_range": (110, 210),
    },
    "Social Media": {
        "budget_range": (5000, 20000),
        "impr_per_dollar": (65, 115),
        "ctr_range": (0.015, 0.032),
        "lead_rate_range": (0.10, 0.20),
        "conv_rate_from_click": (0.030, 0.060),
        "aov_range": (85, 165),
    },
    "Content Marketing": {
        "budget_range": (3500, 12000),
        "impr_per_dollar": (30, 55),
        "ctr_range": (0.022, 0.042),
        "lead_rate_range": (0.20, 0.34),
        "conv_rate_from_click": (0.040, 0.075),
        "aov_range": (105, 190),
    },
    "Influencer Marketing": {
        "budget_range": (5500, 18000),
        "impr_per_dollar": (45, 85),
        "ctr_range": (0.018, 0.038),
        "lead_rate_range": (0.11, 0.22),
        "conv_rate_from_click": (0.025, 0.055),
        "aov_range": (95, 185),
    },
    "Display Ads": {
        "budget_range": (4500, 16000),
        "impr_per_dollar": (90, 160),
        "ctr_range": (0.006, 0.014),
        "lead_rate_range": (0.08, 0.16),
        "conv_rate_from_click": (0.018, 0.038),
        "aov_range": (80, 145),
    },
}

CAMPAIGN_TYPES = [
    "Brand Awareness",
    "Lead Generation",
    "Product Launch",
    "Retargeting",
    "Seasonal Promotion",
]

CAMPAIGN_THEMES = {
    "Brand Awareness": ["Brand Spotlight", "Reach Boost", "Market Expansion", "Visibility Drive"],
    "Lead Generation": ["Webinar Funnel", "Ebook Download", "Free Trial", "Demo Request"],
    "Product Launch": ["V2 Release", "New Suite Launch", "Feature Premiere", "Flagship Rollout"],
    "Retargeting": ["Cart Recovery", "Warm Audience", "Win-Back Offer", "Re-engagement"],
    "Seasonal Promotion": ["Spring Sale", "Summer Flash", "Festive Mega", "Year-End Clearance"],
}


def generate_clean_base(n_campaigns: int = 120) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    channels = list(CHANNEL_PROFILES.keys())
    records = []

    for idx in range(1, n_campaigns + 1):
        month = ((idx - 1) % 12) + 1
        channel = channels[(idx - 1 + rng.integers(0, 2)) % len(channels)]
        ctype = CAMPAIGN_TYPES[(idx * 3 + rng.integers(0, 3)) % len(CAMPAIGN_TYPES)]
        profile = CHANNEL_PROFILES[channel]

        # Start date distributed within the target month in 2025
        day = int(rng.integers(1, 20))
        start_dt = datetime(2025, month, day)
        duration_days = int(rng.integers(10, 29))
        end_dt = start_dt + timedelta(days=duration_days)

        # Q4 seasonal boost (Oct-Dec) and summer dip (Jul)
        seasonal_factor = 1.25 if month in (10, 11, 12) else (0.88 if month == 7 else 1.0)

        budget = round(float(rng.uniform(*profile["budget_range"]) * seasonal_factor), 2)
        # Spend between 78% and 106% of budget (captures under-utilization and slight overspend)
        spend_ratio = float(rng.uniform(0.78, 1.06))
        spent = round(budget * spend_ratio, 2)

        impr_mult = float(rng.uniform(*profile["impr_per_dollar"]))
        impressions = int(round(spent * impr_mult))

        ctr = float(rng.uniform(*profile["ctr_range"]))
        clicks = max(1, int(round(impressions * ctr)))

        lead_rate = float(rng.uniform(*profile["lead_rate_range"]))
        leads = max(1, int(round(clicks * lead_rate)))

        conv_rate = float(rng.uniform(*profile["conv_rate_from_click"]))
        # Retargeting converts slightly better; Brand Awareness slightly lower
        if ctype == "Retargeting":
            conv_rate *= 1.18
        elif ctype == "Brand Awareness":
            conv_rate *= 0.80

        conversions = max(1, min(clicks, int(round(clicks * conv_rate))))
        aov = float(rng.uniform(*profile["aov_range"]))

        # Introduce realistic underperforming campaigns (~10% of campaigns)
        if idx in (11, 29, 47, 66, 83, 102, 114):
            conversions = max(1, int(round(conversions * 0.35)))
            aov *= 0.65

        revenue = round(conversions * aov, 2)
        cac = round(spent / conversions, 2)

        theme = CAMPAIGN_THEMES[ctype][idx % len(CAMPAIGN_THEMES[ctype])]
        month_abbr = start_dt.strftime("%b")
        campaign_name = f"{month_abbr} {theme} - {channel.split()[0]}"

        records.append(
            {
                "Campaign_ID": f"CMP-2025-{idx:03d}",
                "Campaign_Name": campaign_name,
                "Campaign_Type": ctype,
                "Marketing_Channel": channel,
                "Campaign_Start_Date": start_dt.strftime("%Y-%m-%d"),
                "Campaign_End_Date": end_dt.strftime("%Y-%m-%d"),
                "Marketing_Budget": budget,
                "Amount_Spent": spent,
                "Impressions": impressions,
                "Clicks": clicks,
                "Leads_Generated": leads,
                "Conversions": conversions,
                "Revenue_Generated": revenue,
                "Customer_Acquisition_Cost": cac,
            }
        )

    return pd.DataFrame(records)


def inject_data_quality_issues(df: pd.DataFrame) -> pd.DataFrame:
    """Inject realistic data quality issues for Module 2 cleaning demonstration."""
    dirty = df.copy().astype(object)
    rng = np.random.default_rng(SEED + 99)

    # 1. Inconsistent date formats
    for i in [3, 18, 35, 52, 74, 96]:
        dt = datetime.strptime(str(dirty.loc[i, "Campaign_Start_Date"]), "%Y-%m-%d")
        dirty.loc[i, "Campaign_Start_Date"] = dt.strftime("%d/%m/%Y")
    for i in [7, 25, 44, 68, 88, 110]:
        dt = datetime.strptime(str(dirty.loc[i, "Campaign_End_Date"]), "%Y-%m-%d")
        dirty.loc[i, "Campaign_End_Date"] = dt.strftime("%m-%d-%Y")

    # 2. Inconsistent casing and extra whitespace in categorical columns
    for i in [2, 15, 41, 79]:
        dirty.loc[i, "Marketing_Channel"] = f"  {str(dirty.loc[i, 'Marketing_Channel']).lower()} "
    for i in [9, 33, 61, 105]:
        dirty.loc[i, "Campaign_Type"] = str(dirty.loc[i, "Campaign_Type"]).upper()

    # 3. Currency symbols / commas in numeric fields
    for i in [5, 22, 58, 91]:
        val = float(dirty.loc[i, "Amount_Spent"])
        dirty.loc[i, "Amount_Spent"] = f"${val:,.2f}"
    for i in [12, 48, 85]:
        val = float(dirty.loc[i, "Revenue_Generated"])
        dirty.loc[i, "Revenue_Generated"] = f"${val:,.2f}"

    # 4. Missing values (NaN)
    for i in [14, 53, 97]:
        dirty.loc[i, "Leads_Generated"] = np.nan
    for i in [20, 64, 108]:
        dirty.loc[i, "Customer_Acquisition_Cost"] = np.nan
    for i in [31, 77]:
        dirty.loc[i, "Marketing_Budget"] = np.nan

    # 5. Add 5 duplicate rows
    duplicates = dirty.iloc[[4, 19, 45, 72, 101]].copy()
    dirty = pd.concat([dirty, duplicates], ignore_index=True)

    # Shuffle slightly so duplicates are not all at the bottom
    shuffled_idx = rng.permutation(len(dirty))
    dirty = dirty.iloc[shuffled_idx].reset_index(drop=True)
    return dirty


def main() -> None:
    os.makedirs(os.path.dirname(RAW_OUTPUT_PATH), exist_ok=True)
    base_df = generate_clean_base(n_campaigns=120)
    raw_df = inject_data_quality_issues(base_df)
    raw_df.to_csv(RAW_OUTPUT_PATH, index=False)
    print(f"Generated synthetic raw dataset: {RAW_OUTPUT_PATH}")
    print(f"Total raw rows (including duplicates): {len(raw_df)}, Columns: {len(raw_df.columns)}")


if __name__ == "__main__":
    main()
