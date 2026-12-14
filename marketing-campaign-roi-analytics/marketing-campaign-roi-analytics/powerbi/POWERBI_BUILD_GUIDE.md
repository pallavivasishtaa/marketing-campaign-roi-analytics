# Power BI Desktop Build Guide

This guide explains how to assemble the interactive 5-page **Marketing Campaign Performance and ROI Analysis** dashboard (`.pbix`) in Microsoft Power BI Desktop using the cleaned datasets, custom theme, and DAX measures prepared in this repository.

> **Note:** Power BI Desktop is a Windows GUI application. Because it is not installed in the automated build environment, no `.pbix` binary or screenshots were fabricated. Follow these steps on your local Windows machine with Power BI Desktop to build and save `powerbi/Marketing_Campaign_ROI_Dashboard.pbix`.

---

## Step 1: Import Cleaned Data

1. Open **Power BI Desktop**.
2. Click **Get Data > Text/CSV** and load:
   - `data/processed/marketing_campaigns_clean.csv` (table name: `marketing_campaigns`)
   - `data/processed/dim_date.csv` (table name: `dim_date`)
3. In **Power Query Editor** (if prompted, click **Transform Data**):
   - Verify `Campaign_Start_Date`, `Campaign_End_Date`, and `dim_date[Date]` have data type **Date**.
   - Verify `Marketing_Budget`, `Amount_Spent`, `Revenue_Generated`, and `Customer_Acquisition_Cost` are **Fixed Decimal Number** or **Decimal Number**.
   - Verify `Impressions`, `Clicks`, `Leads_Generated`, and `Conversions` are **Whole Number**.
   - Click **Close & Apply**.

---

## Step 2: Configure the Star Schema & Date Table

1. Go to **Model View** (left sidebar).
2. Create a **One-to-Many (1:*)** relationship:
   - Drag `dim_date[Date]` onto `marketing_campaigns[Campaign_Start_Date]`.
   - Cardinality: **One to Many (1:*)**, Cross-filter direction: **Single**.
3. Go to **Data View**, select `dim_date`:
   - Right-click `dim_date` > **Mark as date table** > select `Date`.
   - Select `Month_Year` > **Column tools > Sort by column** > `Year_Month_Sort` (ensures Jan–Dec chronological sorting).

---

## Step 3: Apply the Custom Theme

1. Go to **View > Themes > Browse for themes**.
2. Select `powerbi/powerbi_theme.json`.
3. This applies the corporate Navy/Teal/Slate/Amber/Coral palette, Segoe UI typography, rounded card borders, and subtle shadows across all pages.

---

## Step 4: Create the `_Measures` Table & Add DAX

1. On the **Home** ribbon, click **Enter Data**, name the table `_Measures`, and click **Load**.
2. Open `powerbi/dax_measures.dax`.
3. Create each measure in `_Measures` (**Home > New Measure**) and set formatting:
   - Currency (`$#,##0.00`): `Total Marketing Spend`, `Total Marketing Budget`, `Total Revenue`, `Net Profit`, `Cost Per Click (CPC)`, `Cost Per Lead (CPL)`, `Customer Acquisition Cost (CAC)`
   - Percentage (`0.00%`): `Click-Through Rate (CTR)`, `Conversion Rate`, `Lead-to-Conversion Rate`, `Return on Marketing Investment (ROMI)`, `Budget Utilization %`
   - Whole Number (`#,##0`): `Total Impressions`, `Total Clicks`, `Total Leads`, `Total Conversions`, `Total Campaigns`, `Profitable Campaigns`, `Underperforming Campaigns`
4. Add the two **Calculated Columns** (`Campaign_ROMI_Pct` and `Campaign_Profitability_Tier`) to the `marketing_campaigns` table (**Table tools > New column**).
5. Hide the dummy `Column1` in `_Measures` so it appears as a clean measure folder.

---

## Step 5: Global Header, Navigation & Interactive Slicers

On **all 5 pages**, reserve the top strip (`0–110 px`) for:
- **Title Banner** (left): Dashboard title + active page subtitle.
- **Page Navigator** (top-right): **Insert > Buttons > Navigator > Page navigator** (styled with rounded pills, active tab highlighted in `#1E3A5F`).
- **4 Interactive Slicers** (horizontal bar below header, synced across pages via **View > Sync slicers**):
  1. `dim_date[Date]` (Between / Date Range slider)
  2. `marketing_campaigns[Campaign_Name]` (Dropdown with Search enabled)
  3. `marketing_campaigns[Marketing_Channel]` (Dropdown / Tile)
  4. `marketing_campaigns[Campaign_Type]` (Dropdown / Tile)

---

## Step 6: Build the 5 Dashboard Pages

### Page 1: Executive Overview
- **Top KPI Row (4 Cards)**:
  - `Total Marketing Spend` (Expected unfiltered: `$1,159,858.61`)
  - `Total Revenue` (Expected unfiltered: `$12,857,352.08`)
  - `Total Conversions` (Expected unfiltered: `89,078`)
  - `Return on Marketing Investment (ROMI)` (Expected unfiltered: `1,008.53%`)
- **Main Left Visual (60% width)**: **Line and Clustered Column Chart** — *Monthly Performance Trends*
  - X-axis: `dim_date[Month_Year]`
  - Column Y-axis: `Total Marketing Spend`, `Total Revenue`
  - Line Y-axis: `Return on Marketing Investment (ROMI)`
- **Main Right Visual (40% width)**: **Bar Chart / Donut Chart** — *Revenue & Spend by Marketing Channel*
- **Bottom Table**: **Table** — *Campaign Performance Overview* (`Campaign_Name`, `Marketing_Channel`, `Campaign_Type`, `Total Marketing Spend`, `Total Revenue`, `Total Conversions`, `Return on Marketing Investment (ROMI)` with conditional data bars/colors).

### Page 2: Campaign Performance
- **Top KPI Row**: `Total Campaigns` (`120`), `Total Marketing Spend`, `Total Revenue`, `Net Profit` (`$11,697,493.47`).
- **Left Visual**: **Clustered Bar Chart** — *Campaign-wise Expenditure vs. Revenue* (Top 15 by Revenue).
- **Right Top Visual**: **Clustered Bar Chart** — *Top 10 Best-Performing Campaigns by ROMI* (Filter: Top N = 10 by `Return on Marketing Investment (ROMI)`).
- **Right Bottom Visual**: **Clustered Bar Chart** — *Bottom 10 Worst-Performing Campaigns by ROMI* (Filter: Bottom N = 10 by `Return on Marketing Investment (ROMI)`, conditional color `#EF4444` for negative ROMI).

### Page 3: Channel Performance
- **Top KPI Row**: `Total Impressions` (`76,745,486`), `Total Clicks` (`1,797,672`), `Click-Through Rate (CTR)` (`2.34%`), `Conversion Rate` (`4.96%`).
- **Top Left**: **Clustered Column Chart** — *Clicks & Conversions by Marketing Channel*.
- **Top Right**: **Line and Clustered Column Chart** — *CTR % vs. Conversion Rate % by Channel*.
- **Bottom Left**: **Treemap or Clustered Bar Chart** — *Revenue & ROMI by Marketing Channel* (highlights `Email Marketing` at `1,817.05%` ROMI and `Paid Search` at `$3.93M` revenue).
- **Bottom Right**: **Matrix / Table** — *Channel Scorecard* (`Marketing_Channel`, `Total Campaigns`, `Total Marketing Spend`, `Total Revenue`, `CTR`, `Conversion Rate`, `CPC`, `CAC`, `ROMI`).

### Page 4: Customer Acquisition Analysis
- **Top KPI Row**: `Customer Acquisition Cost (CAC)` (`$13.02`), `Total Leads` (`328,825`), `Total Conversions` (`89,078`), `Cost Per Lead (CPL)` (`$3.53`), `Lead-to-Conversion Rate` (`27.09%`).
- **Top Left**: **Funnel Chart** — *Marketing Conversion Funnel* (`Total Impressions` -> `Total Clicks` -> `Total Leads` -> `Total Conversions`).
- **Top Right**: **Line Chart** — *Monthly Customer Acquisition Trends* (`Total Conversions` & `CAC` over `dim_date[Month_Year]`).
- **Bottom Visual**: **Clustered Bar Chart** — *CAC & Cost Per Click (CPC) by Marketing Channel* (shows `Display Ads` highest CAC at `$32.21` vs. `Email Marketing` lowest at `$7.22`).

### Page 5: ROI Analysis
- **Top KPI Row**: `Return on Marketing Investment (ROMI)` (`1,008.53%`), `Budget Utilization %` (`91.92%`), `Profitable Campaigns` (`117`), `Underperforming Campaigns` (`3`).
- **Top Left**: **Scatter Chart** — *Marketing Expenditure vs. Revenue by Campaign*
  - Values: `marketing_campaigns[Campaign_Name]`
  - X-axis: `Total Marketing Spend`, Y-axis: `Total Revenue`, Size: `Total Conversions`, Legend: `Marketing_Channel`.
- **Top Right**: **Line Chart** — *Monthly ROMI Trend* (`Return on Marketing Investment (ROMI)` over `dim_date[Month_Year]`).
- **Bottom Left**: **Gauge or Clustered Bar Chart** — *Budget Utilization % by Channel & Campaign Type* (`Total Marketing Spend` vs. `Total Marketing Budget`).
- **Bottom Right**: **Donut Chart + Detail Table** — *Profitable vs. Loss-Making Campaigns* using `Campaign_Profitability_Tier` (enables clicking "Loss-Making (< 0%)" to isolate the 3 negative-ROMI Display Ads campaigns).

---

## Step 7: Validate Numbers & Save Screenshots

1. Clear all slicers and verify Page 1 KPI cards match `data/processed/kpi_summary.json` and SQLite Query 1 (`$1,159,858.61` spend, `$12,857,352.08` revenue, `89,078` conversions, `1,008.53%` ROMI).
2. Test each slicer (`Date`, `Campaign_Name`, `Marketing_Channel`, `Campaign_Type`) to confirm cross-filtering updates all visuals without `NaN` or broken ratios.
3. Save the file as `powerbi/Marketing_Campaign_ROI_Dashboard.pbix`.
4. Capture full-screen PNG screenshots of all 5 pages into `screenshots/` (see `screenshots/README.md`).
