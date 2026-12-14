-- ============================================================================
-- schema.sql
-- Module 3: SQL Database Schema for Marketing Campaign Performance & ROI
-- Target RDBMS: SQLite 3 (compatible with standard ANSI SQL / PostgreSQL)
-- ============================================================================

DROP VIEW IF EXISTS vw_campaign_kpis;
DROP TABLE IF EXISTS marketing_campaigns;
DROP TABLE IF EXISTS dim_date;

-- Date Dimension Table (supports time-series & Power BI Star Schema)
CREATE TABLE dim_date (
    Date TEXT PRIMARY KEY,
    Year INTEGER NOT NULL,
    Quarter TEXT NOT NULL,
    Month_Number INTEGER NOT NULL,
    Month_Name TEXT NOT NULL,
    Month_Year TEXT NOT NULL,
    Year_Month_Sort INTEGER NOT NULL,
    Week_Number INTEGER NOT NULL,
    Day_of_Week TEXT NOT NULL
);

-- Fact Table: Cleaned Marketing Campaigns
CREATE TABLE marketing_campaigns (
    Campaign_ID TEXT PRIMARY KEY,
    Campaign_Name TEXT NOT NULL,
    Campaign_Type TEXT NOT NULL,
    Marketing_Channel TEXT NOT NULL,
    Campaign_Start_Date TEXT NOT NULL,
    Campaign_End_Date TEXT NOT NULL,
    Marketing_Budget REAL NOT NULL CHECK (Marketing_Budget >= 0),
    Amount_Spent REAL NOT NULL CHECK (Amount_Spent >= 0),
    Impressions INTEGER NOT NULL CHECK (Impressions >= 0),
    Clicks INTEGER NOT NULL CHECK (Clicks >= 0),
    Leads_Generated INTEGER NOT NULL CHECK (Leads_Generated >= 0),
    Conversions INTEGER NOT NULL CHECK (Conversions >= 0),
    Revenue_Generated REAL NOT NULL CHECK (Revenue_Generated >= 0),
    Customer_Acquisition_Cost REAL NOT NULL CHECK (Customer_Acquisition_Cost >= 0),
    Campaign_Duration_Days INTEGER NOT NULL CHECK (Campaign_Duration_Days > 0),
    Start_Month TEXT NOT NULL,
    Start_Quarter TEXT NOT NULL,
    FOREIGN KEY (Campaign_Start_Date) REFERENCES dim_date(Date)
);

CREATE INDEX idx_campaigns_channel ON marketing_campaigns(Marketing_Channel);
CREATE INDEX idx_campaigns_type ON marketing_campaigns(Campaign_Type);
CREATE INDEX idx_campaigns_start_month ON marketing_campaigns(Start_Month);

-- Analytical View: Campaign-level KPIs
CREATE VIEW vw_campaign_kpis AS
SELECT
    Campaign_ID,
    Campaign_Name,
    Campaign_Type,
    Marketing_Channel,
    Campaign_Start_Date,
    Campaign_End_Date,
    Start_Month,
    Start_Quarter,
    Marketing_Budget,
    Amount_Spent,
    Impressions,
    Clicks,
    Leads_Generated,
    Conversions,
    Revenue_Generated,
    ROUND(Revenue_Generated - Amount_Spent, 2) AS Net_Profit,
    ROUND(CASE WHEN Impressions > 0 THEN (Clicks * 100.0) / Impressions ELSE 0 END, 2) AS CTR_Pct,
    ROUND(CASE WHEN Clicks > 0 THEN (Conversions * 100.0) / Clicks ELSE 0 END, 2) AS Conversion_Rate_Pct,
    ROUND(CASE WHEN Clicks > 0 THEN Amount_Spent / Clicks ELSE 0 END, 2) AS CPC,
    ROUND(CASE WHEN Conversions > 0 THEN Amount_Spent / Conversions ELSE 0 END, 2) AS CAC,
    ROUND(CASE WHEN Amount_Spent > 0 THEN ((Revenue_Generated - Amount_Spent) * 100.0) / Amount_Spent ELSE 0 END, 2) AS ROMI_Pct,
    ROUND(CASE WHEN Marketing_Budget > 0 THEN (Amount_Spent * 100.0) / Marketing_Budget ELSE 0 END, 2) AS Budget_Utilization_Pct
FROM marketing_campaigns;
