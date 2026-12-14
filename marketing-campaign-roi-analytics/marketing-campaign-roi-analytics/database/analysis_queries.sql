-- ============================================================================
-- analysis_queries.sql
-- Module 3: SQL Analytical Queries for Marketing Campaign Performance & ROI
-- ============================================================================

-- Q1: Executive Portfolio Summary (All 10 Core KPIs)
SELECT
    COUNT(*) AS Total_Campaigns,
    ROUND(SUM(Marketing_Budget), 2) AS Total_Budget,
    ROUND(SUM(Amount_Spent), 2) AS Total_Marketing_Spend,
    ROUND(SUM(Revenue_Generated), 2) AS Total_Revenue,
    ROUND(SUM(Revenue_Generated) - SUM(Amount_Spent), 2) AS Total_Net_Profit,
    SUM(Impressions) AS Total_Impressions,
    SUM(Clicks) AS Total_Clicks,
    SUM(Leads_Generated) AS Total_Leads,
    SUM(Conversions) AS Total_Conversions,
    ROUND((SUM(Clicks) * 100.0) / NULLIF(SUM(Impressions), 0), 2) AS Overall_CTR_Pct,
    ROUND((SUM(Conversions) * 100.0) / NULLIF(SUM(Clicks), 0), 2) AS Overall_Conversion_Rate_Pct,
    ROUND(SUM(Amount_Spent) / NULLIF(SUM(Clicks), 0), 2) AS Overall_CPC,
    ROUND(SUM(Amount_Spent) / NULLIF(SUM(Conversions), 0), 2) AS Overall_CAC,
    ROUND(((SUM(Revenue_Generated) - SUM(Amount_Spent)) * 100.0) / NULLIF(SUM(Amount_Spent), 0), 2) AS Overall_ROMI_Pct
FROM marketing_campaigns;

-- Q2: Marketing Channel Performance Comparison (Ranked by ROMI)
SELECT
    Marketing_Channel,
    COUNT(*) AS Campaigns,
    ROUND(SUM(Amount_Spent), 2) AS Total_Spend,
    ROUND(SUM(Revenue_Generated), 2) AS Total_Revenue,
    ROUND(SUM(Revenue_Generated) - SUM(Amount_Spent), 2) AS Net_Profit,
    SUM(Impressions) AS Total_Impressions,
    SUM(Clicks) AS Total_Clicks,
    SUM(Leads_Generated) AS Total_Leads,
    SUM(Conversions) AS Total_Conversions,
    ROUND((SUM(Clicks) * 100.0) / NULLIF(SUM(Impressions), 0), 2) AS CTR_Pct,
    ROUND((SUM(Conversions) * 100.0) / NULLIF(SUM(Clicks), 0), 2) AS Conversion_Rate_Pct,
    ROUND(SUM(Amount_Spent) / NULLIF(SUM(Clicks), 0), 2) AS CPC,
    ROUND(SUM(Amount_Spent) / NULLIF(SUM(Conversions), 0), 2) AS CAC,
    ROUND(((SUM(Revenue_Generated) - SUM(Amount_Spent)) * 100.0) / NULLIF(SUM(Amount_Spent), 0), 2) AS ROMI_Pct
FROM marketing_campaigns
GROUP BY Marketing_Channel
ORDER BY ROMI_Pct DESC;

-- Q3: Campaign Type Performance Breakdown
SELECT
    Campaign_Type,
    COUNT(*) AS Campaigns,
    ROUND(SUM(Amount_Spent), 2) AS Total_Spend,
    ROUND(SUM(Revenue_Generated), 2) AS Total_Revenue,
    SUM(Leads_Generated) AS Total_Leads,
    SUM(Conversions) AS Total_Conversions,
    ROUND((SUM(Conversions) * 100.0) / NULLIF(SUM(Clicks), 0), 2) AS Conversion_Rate_Pct,
    ROUND(SUM(Amount_Spent) / NULLIF(SUM(Conversions), 0), 2) AS CAC,
    ROUND(((SUM(Revenue_Generated) - SUM(Amount_Spent)) * 100.0) / NULLIF(SUM(Amount_Spent), 0), 2) AS ROMI_Pct
FROM marketing_campaigns
GROUP BY Campaign_Type
ORDER BY ROMI_Pct DESC;

-- Q4: Monthly Performance & Return Trends
SELECT
    Start_Month,
    COUNT(*) AS Campaigns,
    ROUND(SUM(Amount_Spent), 2) AS Monthly_Spend,
    ROUND(SUM(Revenue_Generated), 2) AS Monthly_Revenue,
    SUM(Leads_Generated) AS Monthly_Leads,
    SUM(Conversions) AS Monthly_Conversions,
    ROUND(SUM(Amount_Spent) / NULLIF(SUM(Conversions), 0), 2) AS Monthly_CAC,
    ROUND(((SUM(Revenue_Generated) - SUM(Amount_Spent)) * 100.0) / NULLIF(SUM(Amount_Spent), 0), 2) AS Monthly_ROMI_Pct
FROM marketing_campaigns
GROUP BY Start_Month
ORDER BY Start_Month;

-- Q5: Top 10 Best-Performing Campaigns by ROMI
SELECT
    Campaign_ID,
    Campaign_Name,
    Marketing_Channel,
    Campaign_Type,
    Amount_Spent,
    Revenue_Generated,
    Conversions,
    CAC,
    ROMI_Pct
FROM vw_campaign_kpis
ORDER BY ROMI_Pct DESC
LIMIT 10;

-- Q6: Bottom 10 Worst-Performing Campaigns by ROMI
SELECT
    Campaign_ID,
    Campaign_Name,
    Marketing_Channel,
    Campaign_Type,
    Amount_Spent,
    Revenue_Generated,
    Conversions,
    CAC,
    ROMI_Pct
FROM vw_campaign_kpis
ORDER BY ROMI_Pct ASC
LIMIT 10;

-- Q7: Budget Utilization & Profitability Classification
SELECT
    CASE
        WHEN ROMI_Pct >= 100 THEN 'High Profit (ROMI >= 100%)'
        WHEN ROMI_Pct >= 0 THEN 'Profitable (0% <= ROMI < 100%)'
        ELSE 'Loss-Making (ROMI < 0%)'
    END AS Performance_Tier,
    COUNT(*) AS Campaign_Count,
    ROUND(SUM(Marketing_Budget), 2) AS Total_Budget,
    ROUND(SUM(Amount_Spent), 2) AS Total_Spent,
    ROUND(SUM(Revenue_Generated), 2) AS Total_Revenue,
    ROUND((SUM(Amount_Spent) * 100.0) / NULLIF(SUM(Marketing_Budget), 0), 2) AS Budget_Utilization_Pct
FROM vw_campaign_kpis
GROUP BY Performance_Tier
ORDER BY Total_Revenue DESC;
