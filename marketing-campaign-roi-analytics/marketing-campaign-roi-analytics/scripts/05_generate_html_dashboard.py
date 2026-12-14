"""
05_generate_html_dashboard.py
-----------------------------
Generates a self-contained, interactive 5-page executive HTML dashboard
(dashboard/index.html) directly from data/processed/marketing_campaigns_clean.csv.
Works by double-clicking in any modern browser (Chrome, Edge) with zero setup.
"""

from __future__ import annotations

import json
import os
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN_CSV = os.path.join(PROJECT_ROOT, "data", "processed", "marketing_campaigns_clean.csv")
OUT_HTML = os.path.join(PROJECT_ROOT, "dashboard", "index.html")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Marketing Campaign Performance & ROI Analysis</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
  <style>
    :root {
      --navy: #1E3A5F;
      --navy-dark: #142842;
      --teal: #0D9488;
      --blue: #3B82F6;
      --amber: #F59E0B;
      --red: #EF4444;
      --green: #10B981;
      --bg: #F1F5F9;
      --card: #FFFFFF;
      --text: #0F172A;
      --muted: #64748B;
      --border: #E2E8F0;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.45;
    }
    header {
      background: linear-gradient(135deg, var(--navy-dark), var(--navy));
      color: #fff;
      padding: 16px 28px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      box-shadow: 0 2px 10px rgba(15, 23, 42, 0.15);
    }
    header h1 { font-size: 1.3rem; font-weight: 700; letter-spacing: 0.2px; }
    header p { font-size: 0.82rem; color: #CBD5E1; margin-top: 2px; }
    .tabs {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
    .tab-btn {
      background: rgba(255, 255, 255, 0.12);
      color: #E2E8F0;
      border: 1px solid rgba(255, 255, 255, 0.18);
      padding: 8px 14px;
      border-radius: 8px;
      font-size: 0.84rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .tab-btn:hover { background: rgba(255, 255, 255, 0.22); color: #fff; }
    .tab-btn.active {
      background: #fff;
      color: var(--navy);
      border-color: #fff;
      box-shadow: 0 2px 6px rgba(0, 0, 0, 0.18);
    }
    .slicers {
      background: var(--card);
      border-bottom: 1px solid var(--border);
      padding: 12px 28px;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 12px;
      align-items: end;
    }
    .slicer-group label {
      display: block;
      font-size: 0.72rem;
      font-weight: 700;
      text-transform: uppercase;
      color: var(--muted);
      margin-bottom: 4px;
      letter-spacing: 0.4px;
    }
    .slicer-group select, .slicer-group input {
      width: 100%;
      padding: 7px 10px;
      border: 1px solid var(--border);
      border-radius: 6px;
      font-size: 0.85rem;
      color: var(--text);
      background: #F8FAFC;
    }
    .reset-btn {
      padding: 8px 14px;
      background: var(--navy);
      color: #fff;
      border: none;
      border-radius: 6px;
      font-size: 0.84rem;
      font-weight: 600;
      cursor: pointer;
    }
    .reset-btn:hover { background: var(--navy-dark); }
    main {
      max-width: 1400px;
      margin: 0 auto;
      padding: 20px 28px 36px;
    }
    .page { display: none; }
    .page.active { display: block; }
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 16px;
      margin-bottom: 20px;
    }
    .kpi-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px 18px;
      box-shadow: 0 1px 4px rgba(15, 23, 42, 0.05);
      border-top: 4px solid var(--navy);
    }
    .kpi-card.teal { border-top-color: var(--teal); }
    .kpi-card.blue { border-top-color: var(--blue); }
    .kpi-card.amber { border-top-color: var(--amber); }
    .kpi-card.red { border-top-color: var(--red); }
    .kpi-card.green { border-top-color: var(--green); }
    .kpi-label {
      font-size: 0.78rem;
      font-weight: 600;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.3px;
    }
    .kpi-value {
      font-size: 1.75rem;
      font-weight: 700;
      color: var(--text);
      margin-top: 6px;
    }
    .kpi-sub {
      font-size: 0.76rem;
      color: var(--muted);
      margin-top: 4px;
    }
    .chart-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 18px;
      margin-bottom: 20px;
    }
    .panel {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px 18px;
      box-shadow: 0 1px 4px rgba(15, 23, 42, 0.05);
    }
    .panel.full { grid-column: 1 / -1; }
    .panel h3 {
      font-size: 0.95rem;
      font-weight: 700;
      color: var(--navy);
      margin-bottom: 12px;
    }
    .chart-box { position: relative; height: 310px; width: 100%; }
    .table-wrap { overflow-x: auto; max-height: 360px; }
    table { width: 100%; border-collapse: collapse; font-size: 0.83rem; }
    th, td {
      padding: 9px 10px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      white-space: nowrap;
    }
    th {
      background: #F8FAFC;
      color: var(--navy);
      font-weight: 700;
      position: sticky;
      top: 0;
    }
    td.num, th.num { text-align: right; }
    .badge {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 0.74rem;
      font-weight: 700;
    }
    .badge.pos { background: #D1FAE5; color: #065F46; }
    .badge.neg { background: #FEE2E2; color: #991B1B; }
    .funnel-row {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 14px;
    }
    .funnel-label { width: 130px; font-size: 0.84rem; font-weight: 600; color: var(--navy); }
    .funnel-bar-bg {
      flex: 1;
      background: #E2E8F0;
      border-radius: 8px;
      height: 32px;
      overflow: hidden;
    }
    .funnel-bar-fill {
      height: 100%;
      background: linear-gradient(90deg, var(--navy), var(--teal));
      color: #fff;
      font-size: 0.8rem;
      font-weight: 700;
      display: flex;
      align-items: center;
      padding-left: 10px;
      border-radius: 8px;
    }
    footer {
      text-align: center;
      font-size: 0.78rem;
      color: var(--muted);
      padding: 12px 20px 24px;
    }
    @media (max-width: 960px) {
      .kpi-grid { grid-template-columns: repeat(2, 1fr); }
      .chart-grid { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Marketing Campaign Performance &amp; ROI Analysis</h1>
      <p>Interactive Analytics Companion &bull; Synthetic Dataset (120 Campaigns &bull; Jan&ndash;Dec 2025)</p>
    </div>
    <div class="tabs">
      <button class="tab-btn active" data-page="page1">1. Executive Overview</button>
      <button class="tab-btn" data-page="page2">2. Campaign Performance</button>
      <button class="tab-btn" data-page="page3">3. Channel Performance</button>
      <button class="tab-btn" data-page="page4">4. Customer Acquisition</button>
      <button class="tab-btn" data-page="page5">5. ROI Analysis</button>
    </div>
  </header>

  <section class="slicers">
    <div class="slicer-group">
      <label for="fStart">Start Date (From)</label>
      <input type="date" id="fStart" />
    </div>
    <div class="slicer-group">
      <label for="fEnd">Start Date (To)</label>
      <input type="date" id="fEnd" />
    </div>
    <div class="slicer-group">
      <label for="fChannel">Marketing Channel</label>
      <select id="fChannel"><option value="ALL">All Channels</option></select>
    </div>
    <div class="slicer-group">
      <label for="fType">Campaign Type</label>
      <select id="fType"><option value="ALL">All Types</option></select>
    </div>
    <div class="slicer-group">
      <label for="fCampaign">Campaign Name</label>
      <select id="fCampaign"><option value="ALL">All Campaigns</option></select>
    </div>
    <div class="slicer-group">
      <button class="reset-btn" id="resetBtn">Reset Filters</button>
    </div>
  </section>

  <main>
    <!-- PAGE 1: EXECUTIVE OVERVIEW -->
    <section id="page1" class="page active">
      <div class="kpi-grid">
        <div class="kpi-card"><div class="kpi-label">Total Marketing Spend</div><div class="kpi-value" id="p1-spend">-</div><div class="kpi-sub" id="p1-budget-sub">-</div></div>
        <div class="kpi-card teal"><div class="kpi-label">Total Revenue</div><div class="kpi-value" id="p1-rev">-</div><div class="kpi-sub" id="p1-profit-sub">-</div></div>
        <div class="kpi-card blue"><div class="kpi-label">Total Conversions</div><div class="kpi-value" id="p1-conv">-</div><div class="kpi-sub" id="p1-cac-sub">-</div></div>
        <div class="kpi-card green"><div class="kpi-label">Overall ROMI</div><div class="kpi-value" id="p1-romi">-</div><div class="kpi-sub" id="p1-camp-sub">-</div></div>
      </div>
      <div class="chart-grid">
        <div class="panel"><h3>Monthly Revenue, Spend &amp; ROMI Trends</h3><div class="chart-box"><canvas id="c-monthly"></canvas></div></div>
        <div class="panel"><h3>Revenue vs. Spend by Marketing Channel</h3><div class="chart-box"><canvas id="c-ch-rev"></canvas></div></div>
      </div>
      <div class="panel">
        <h3>Campaign Performance Overview</h3>
        <div class="table-wrap"><table id="t-overview"></table></div>
      </div>
    </section>

    <!-- PAGE 2: CAMPAIGN PERFORMANCE -->
    <section id="page2" class="page">
      <div class="kpi-grid">
        <div class="kpi-card"><div class="kpi-label">Total Campaigns</div><div class="kpi-value" id="p2-count">-</div></div>
        <div class="kpi-card blue"><div class="kpi-label">Total Marketing Spend</div><div class="kpi-value" id="p2-spend">-</div></div>
        <div class="kpi-card teal"><div class="kpi-label">Total Revenue</div><div class="kpi-value" id="p2-rev">-</div></div>
        <div class="kpi-card green"><div class="kpi-label">Net Profit</div><div class="kpi-value" id="p2-profit">-</div></div>
      </div>
      <div class="chart-grid">
        <div class="panel"><h3>Top 10 Best-Performing Campaigns (ROMI %)</h3><div class="chart-box"><canvas id="c-top10"></canvas></div></div>
        <div class="panel"><h3>Bottom 10 Worst-Performing Campaigns (ROMI %)</h3><div class="chart-box"><canvas id="c-bot10"></canvas></div></div>
        <div class="panel full"><h3>Top 15 Campaigns: Expenditure vs. Revenue</h3><div class="chart-box"><canvas id="c-camp-comp"></canvas></div></div>
      </div>
    </section>

    <!-- PAGE 3: CHANNEL PERFORMANCE -->
    <section id="page3" class="page">
      <div class="kpi-grid">
        <div class="kpi-card"><div class="kpi-label">Total Impressions</div><div class="kpi-value" id="p3-impr">-</div></div>
        <div class="kpi-card blue"><div class="kpi-label">Total Clicks</div><div class="kpi-value" id="p3-clicks">-</div></div>
        <div class="kpi-card teal"><div class="kpi-label">Click-Through Rate (CTR)</div><div class="kpi-value" id="p3-ctr">-</div></div>
        <div class="kpi-card green"><div class="kpi-label">Conversion Rate</div><div class="kpi-value" id="p3-cvr">-</div></div>
      </div>
      <div class="chart-grid">
        <div class="panel"><h3>Clicks &amp; Conversions by Channel</h3><div class="chart-box"><canvas id="c-ch-clicks"></canvas></div></div>
        <div class="panel"><h3>CTR % vs. Conversion Rate % by Channel</h3><div class="chart-box"><canvas id="c-ch-rates"></canvas></div></div>
      </div>
      <div class="panel">
        <h3>Channel Performance Scorecard</h3>
        <div class="table-wrap"><table id="t-channel"></table></div>
      </div>
    </section>

    <!-- PAGE 4: CUSTOMER ACQUISITION -->
    <section id="page4" class="page">
      <div class="kpi-grid">
        <div class="kpi-card amber"><div class="kpi-label">Customer Acquisition Cost (CAC)</div><div class="kpi-value" id="p4-cac">-</div></div>
        <div class="kpi-card blue"><div class="kpi-label">Total Leads Generated</div><div class="kpi-value" id="p4-leads">-</div></div>
        <div class="kpi-card teal"><div class="kpi-label">Total Conversions</div><div class="kpi-value" id="p4-conv">-</div></div>
        <div class="kpi-card"><div class="kpi-label">Cost Per Click (CPC)</div><div class="kpi-value" id="p4-cpc">-</div></div>
      </div>
      <div class="chart-grid">
        <div class="panel"><h3>Marketing Conversion Funnel</h3><div id="funnel-box" style="padding-top:12px;"></div></div>
        <div class="panel"><h3>Monthly Customer Acquisition Cost (CAC) Trend</h3><div class="chart-box"><canvas id="c-cac-trend"></canvas></div></div>
        <div class="panel full"><h3>CAC by Marketing Channel ($)</h3><div class="chart-box"><canvas id="c-ch-cac"></canvas></div></div>
      </div>
    </section>

    <!-- PAGE 5: ROI ANALYSIS -->
    <section id="page5" class="page">
      <div class="kpi-grid">
        <div class="kpi-card green"><div class="kpi-label">Overall ROMI</div><div class="kpi-value" id="p5-romi">-</div></div>
        <div class="kpi-card blue"><div class="kpi-label">Budget Utilization %</div><div class="kpi-value" id="p5-util">-</div></div>
        <div class="kpi-card teal"><div class="kpi-label">Profitable Campaigns (ROMI &ge; 0%)</div><div class="kpi-value" id="p5-prof">-</div></div>
        <div class="kpi-card red"><div class="kpi-label">Loss-Making Campaigns (ROMI &lt; 0%)</div><div class="kpi-value" id="p5-loss">-</div></div>
      </div>
      <div class="chart-grid">
        <div class="panel"><h3>Marketing Spend vs. Revenue by Campaign</h3><div class="chart-box"><canvas id="c-scatter"></canvas></div></div>
        <div class="panel"><h3>Campaign Profitability Breakdown</h3><div class="chart-box"><canvas id="c-donut"></canvas></div></div>
        <div class="panel full"><h3>Monthly ROMI % Return Trend</h3><div class="chart-box"><canvas id="c-romi-trend"></canvas></div></div>
      </div>
    </section>
  </main>

  <footer>
    Marketing Campaign Performance and ROI Analysis &bull; Synthetic Data Demonstration &bull; Python + SQLite + Power BI + DAX
  </footer>

  <script>
    const RAW_DATA = __DATA_JSON__;
    const charts = {};

    const fmtMoney = (v) => "$" + Number(v).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    const fmtCompactMoney = (v) => {
      if (Math.abs(v) >= 1e6) return "$" + (v / 1e6).toFixed(2) + "M";
      if (Math.abs(v) >= 1e3) return "$" + (v / 1e3).toFixed(1) + "K";
      return fmtMoney(v);
    };
    const fmtInt = (v) => Math.round(v).toLocaleString("en-US");
    const fmtPct = (v) => Number(v).toFixed(2) + "%";

    function upsertChart(id, cfg) {
      if (charts[id]) charts[id].destroy();
      const ctx = document.getElementById(id).getContext("2d");
      charts[id] = new Chart(ctx, cfg);
    }

    // Populate slicers
    const dates = RAW_DATA.map(d => d.Campaign_Start_Date).sort();
    document.getElementById("fStart").value = dates[0];
    document.getElementById("fEnd").value = dates[dates.length - 1];

    const fillSelect = (id, values) => {
      const sel = document.getElementById(id);
      [...new Set(values)].sort().forEach(v => {
        const opt = document.createElement("option");
        opt.value = v; opt.textContent = v;
        sel.appendChild(opt);
      });
    };
    fillSelect("fChannel", RAW_DATA.map(d => d.Marketing_Channel));
    fillSelect("fType", RAW_DATA.map(d => d.Campaign_Type));
    fillSelect("fCampaign", RAW_DATA.map(d => d.Campaign_Name));

    // Tab switching
    document.querySelectorAll(".tab-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById(btn.dataset.page).classList.add("active");
      });
    });

    function getFiltered() {
      const s = document.getElementById("fStart").value;
      const e = document.getElementById("fEnd").value;
      const ch = document.getElementById("fChannel").value;
      const tp = document.getElementById("fType").value;
      const cm = document.getElementById("fCampaign").value;
      return RAW_DATA.filter(d =>
        (!s || d.Campaign_Start_Date >= s) &&
        (!e || d.Campaign_Start_Date <= e) &&
        (ch === "ALL" || d.Marketing_Channel === ch) &&
        (tp === "ALL" || d.Campaign_Type === tp) &&
        (cm === "ALL" || d.Campaign_Name === cm)
      );
    }

    function renderAll() {
      const data = getFiltered();
      const sum = (k) => data.reduce((a, b) => a + Number(b[k] || 0), 0);
      const spend = sum("Amount_Spent");
      const budget = sum("Marketing_Budget");
      const rev = sum("Revenue_Generated");
      const profit = rev - spend;
      const impr = sum("Impressions");
      const clicks = sum("Clicks");
      const leads = sum("Leads_Generated");
      const conv = sum("Conversions");
      const ctr = impr ? (clicks / impr) * 100 : 0;
      const cvr = clicks ? (conv / clicks) * 100 : 0;
      const cpc = clicks ? spend / clicks : 0;
      const cac = conv ? spend / conv : 0;
      const romi = spend ? ((rev - spend) / spend) * 100 : 0;
      const util = budget ? (spend / budget) * 100 : 0;

      // Page 1 KPIs
      document.getElementById("p1-spend").textContent = fmtCompactMoney(spend);
      document.getElementById("p1-budget-sub").textContent = `Budget: ${fmtCompactMoney(budget)} (${fmtPct(util)} used)`;
      document.getElementById("p1-rev").textContent = fmtCompactMoney(rev);
      document.getElementById("p1-profit-sub").textContent = `Net Profit: ${fmtCompactMoney(profit)}`;
      document.getElementById("p1-conv").textContent = fmtInt(conv);
      document.getElementById("p1-cac-sub").textContent = `CAC: ${fmtMoney(cac)}`;
      document.getElementById("p1-romi").textContent = fmtPct(romi);
      document.getElementById("p1-camp-sub").textContent = `${data.length} Campaigns`;

      // Monthly grouping
      const byMonth = {};
      data.forEach(d => {
        if (!byMonth[d.Start_Month]) byMonth[d.Start_Month] = { spend: 0, rev: 0, conv: 0 };
        byMonth[d.Start_Month].spend += d.Amount_Spent;
        byMonth[d.Start_Month].rev += d.Revenue_Generated;
        byMonth[d.Start_Month].conv += d.Conversions;
      });
      const months = Object.keys(byMonth).sort();
      const mSpend = months.map(m => byMonth[m].spend);
      const mRev = months.map(m => byMonth[m].rev);
      const mRomi = months.map(m => byMonth[m].spend ? ((byMonth[m].rev - byMonth[m].spend) / byMonth[m].spend) * 100 : 0);
      const mCac = months.map(m => byMonth[m].conv ? byMonth[m].spend / byMonth[m].conv : 0);

      upsertChart("c-monthly", {
        type: "bar",
        data: {
          labels: months,
          datasets: [
            { label: "Revenue ($)", data: mRev, backgroundColor: "#1E3A5F", yAxisID: "y" },
            { label: "Spend ($)", data: mSpend, backgroundColor: "#0D9488", yAxisID: "y" },
            { label: "ROMI (%)", data: mRomi, type: "line", borderColor: "#F59E0B", backgroundColor: "#F59E0B", tension: 0.3, yAxisID: "y1" }
          ]
        },
        options: {
          responsive: true, maintainAspectRatio: false,
          scales: {
            y: { position: "left", ticks: { callback: v => fmtCompactMoney(v) } },
            y1: { position: "right", grid: { drawOnChartArea: false }, ticks: { callback: v => v + "%" } }
          }
        }
      });

      // Channel grouping
      const byCh = {};
      data.forEach(d => {
        if (!byCh[d.Marketing_Channel]) byCh[d.Marketing_Channel] = { count: 0, spend: 0, rev: 0, impr: 0, clicks: 0, leads: 0, conv: 0 };
        const c = byCh[d.Marketing_Channel];
        c.count++; c.spend += d.Amount_Spent; c.rev += d.Revenue_Generated;
        c.impr += d.Impressions; c.clicks += d.Clicks; c.leads += d.Leads_Generated; c.conv += d.Conversions;
      });
      const channels = Object.keys(byCh).sort((a, b) => byCh[b].rev - byCh[a].rev);

      upsertChart("c-ch-rev", {
        type: "bar",
        data: {
          labels: channels,
          datasets: [
            { label: "Revenue ($)", data: channels.map(c => byCh[c].rev), backgroundColor: "#1E3A5F" },
            { label: "Spend ($)", data: channels.map(c => byCh[c].spend), backgroundColor: "#0D9488" }
          ]
        },
        options: { indexAxis: "y", responsive: true, maintainAspectRatio: false, scales: { x: { ticks: { callback: v => fmtCompactMoney(v) } } } }
      });

      // Overview table
      const withRomi = data.map(d => ({
        ...d,
        romi: d.Amount_Spent ? ((d.Revenue_Generated - d.Amount_Spent) / d.Amount_Spent) * 100 : 0
      }));
      document.getElementById("t-overview").innerHTML = `
        <thead><tr><th>ID</th><th>Campaign Name</th><th>Channel</th><th>Type</th><th class="num">Spend</th><th class="num">Revenue</th><th class="num">Conversions</th><th class="num">ROMI</th></tr></thead>
        <tbody>${withRomi.slice(0, 40).map(d => `
          <tr>
            <td>${d.Campaign_ID}</td><td>${d.Campaign_Name}</td><td>${d.Marketing_Channel}</td><td>${d.Campaign_Type}</td>
            <td class="num">${fmtMoney(d.Amount_Spent)}</td><td class="num">${fmtMoney(d.Revenue_Generated)}</td>
            <td class="num">${fmtInt(d.Conversions)}</td>
            <td class="num"><span class="badge ${d.romi >= 0 ? "pos" : "neg"}">${fmtPct(d.romi)}</span></td>
          </tr>`).join("")}</tbody>`;

      // Page 2
      document.getElementById("p2-count").textContent = fmtInt(data.length);
      document.getElementById("p2-spend").textContent = fmtCompactMoney(spend);
      document.getElementById("p2-rev").textContent = fmtCompactMoney(rev);
      document.getElementById("p2-profit").textContent = fmtCompactMoney(profit);

      const top10 = [...withRomi].sort((a, b) => b.romi - a.romi).slice(0, 10);
      const bot10 = [...withRomi].sort((a, b) => a.romi - b.romi).slice(0, 10);
      upsertChart("c-top10", {
        type: "bar",
        data: { labels: top10.map(d => d.Campaign_Name), datasets: [{ label: "ROMI %", data: top10.map(d => d.romi), backgroundColor: "#10B981" }] },
        options: { indexAxis: "y", responsive: true, maintainAspectRatio: false }
      });
      upsertChart("c-bot10", {
        type: "bar",
        data: {
          labels: bot10.map(d => d.Campaign_Name),
          datasets: [{ label: "ROMI %", data: bot10.map(d => d.romi), backgroundColor: bot10.map(d => d.romi < 0 ? "#EF4444" : "#F59E0B") }]
        },
        options: { indexAxis: "y", responsive: true, maintainAspectRatio: false }
      });
      const topRev15 = [...withRomi].sort((a, b) => b.Revenue_Generated - a.Revenue_Generated).slice(0, 15);
      upsertChart("c-camp-comp", {
        type: "bar",
        data: {
          labels: topRev15.map(d => d.Campaign_Name),
          datasets: [
            { label: "Revenue ($)", data: topRev15.map(d => d.Revenue_Generated), backgroundColor: "#1E3A5F" },
            { label: "Spend ($)", data: topRev15.map(d => d.Amount_Spent), backgroundColor: "#3B82F6" }
          ]
        },
        options: { responsive: true, maintainAspectRatio: false, scales: { y: { ticks: { callback: v => fmtCompactMoney(v) } } } }
      });

      // Page 3
      document.getElementById("p3-impr").textContent = fmtInt(impr);
      document.getElementById("p3-clicks").textContent = fmtInt(clicks);
      document.getElementById("p3-ctr").textContent = fmtPct(ctr);
      document.getElementById("p3-cvr").textContent = fmtPct(cvr);

      upsertChart("c-ch-clicks", {
        type: "bar",
        data: {
          labels: channels,
          datasets: [
            { label: "Clicks", data: channels.map(c => byCh[c].clicks), backgroundColor: "#3B82F6" },
            { label: "Conversions", data: channels.map(c => byCh[c].conv), backgroundColor: "#0D9488" }
          ]
        },
        options: { responsive: true, maintainAspectRatio: false }
      });
      upsertChart("c-ch-rates", {
        type: "bar",
        data: {
          labels: channels,
          datasets: [
            { label: "CTR %", data: channels.map(c => byCh[c].impr ? (byCh[c].clicks / byCh[c].impr) * 100 : 0), backgroundColor: "#1E3A5F" },
            { label: "Conversion Rate %", data: channels.map(c => byCh[c].clicks ? (byCh[c].conv / byCh[c].clicks) * 100 : 0), backgroundColor: "#F59E0B" }
          ]
        },
        options: { responsive: true, maintainAspectRatio: false }
      });
      document.getElementById("t-channel").innerHTML = `
        <thead><tr><th>Channel</th><th class="num">Campaigns</th><th class="num">Spend</th><th class="num">Revenue</th><th class="num">CTR</th><th class="num">Conv Rate</th><th class="num">CPC</th><th class="num">CAC</th><th class="num">ROMI</th></tr></thead>
        <tbody>${channels.map(ch => {
          const c = byCh[ch];
          const chRomi = c.spend ? ((c.rev - c.spend) / c.spend) * 100 : 0;
          return `<tr>
            <td><strong>${ch}</strong></td><td class="num">${c.count}</td>
            <td class="num">${fmtMoney(c.spend)}</td><td class="num">${fmtMoney(c.rev)}</td>
            <td class="num">${fmtPct(c.impr ? (c.clicks / c.impr) * 100 : 0)}</td>
            <td class="num">${fmtPct(c.clicks ? (c.conv / c.clicks) * 100 : 0)}</td>
            <td class="num">${fmtMoney(c.clicks ? c.spend / c.clicks : 0)}</td>
            <td class="num">${fmtMoney(c.conv ? c.spend / c.conv : 0)}</td>
            <td class="num"><span class="badge pos">${fmtPct(chRomi)}</span></td>
          </tr>`;
        }).join("")}</tbody>`;

      // Page 4
      document.getElementById("p4-cac").textContent = fmtMoney(cac);
      document.getElementById("p4-leads").textContent = fmtInt(leads);
      document.getElementById("p4-conv").textContent = fmtInt(conv);
      document.getElementById("p4-cpc").textContent = fmtMoney(cpc);

      const funnelSteps = [
        { label: "Impressions", val: impr, pct: 100 },
        { label: "Clicks", val: clicks, pct: impr ? Math.max(8, (clicks / impr) * 100 * 12) : 0 },
        { label: "Leads", val: leads, pct: impr ? Math.max(6, (leads / impr) * 100 * 28) : 0 },
        { label: "Conversions", val: conv, pct: impr ? Math.max(5, (conv / impr) * 100 * 65) : 0 }
      ];
      document.getElementById("funnel-box").innerHTML = funnelSteps.map(s => `
        <div class="funnel-row">
          <div class="funnel-label">${s.label}</div>
          <div class="funnel-bar-bg"><div class="funnel-bar-fill" style="width:${Math.min(100, s.pct).toFixed(1)}%">${fmtInt(s.val)}</div></div>
        </div>`).join("");

      upsertChart("c-cac-trend", {
        type: "line",
        data: { labels: months, datasets: [{ label: "CAC ($)", data: mCac, borderColor: "#F59E0B", backgroundColor: "rgba(245,158,11,0.15)", fill: true, tension: 0.3 }] },
        options: { responsive: true, maintainAspectRatio: false }
      });
      upsertChart("c-ch-cac", {
        type: "bar",
        data: { labels: channels, datasets: [{ label: "CAC ($)", data: channels.map(c => byCh[c].conv ? byCh[c].spend / byCh[c].conv : 0), backgroundColor: "#6366F1" }] },
        options: { responsive: true, maintainAspectRatio: false }
      });

      // Page 5
      const profCount = withRomi.filter(d => d.romi >= 0).length;
      const lossCount = withRomi.filter(d => d.romi < 0).length;
      const highProf = withRomi.filter(d => d.romi >= 100).length;
      const midProf = withRomi.filter(d => d.romi >= 0 && d.romi < 100).length;

      document.getElementById("p5-romi").textContent = fmtPct(romi);
      document.getElementById("p5-util").textContent = fmtPct(util);
      document.getElementById("p5-prof").textContent = fmtInt(profCount);
      document.getElementById("p5-loss").textContent = fmtInt(lossCount);

      const palette = ["#1E3A5F", "#0D9488", "#3B82F6", "#F59E0B", "#6366F1", "#EF4444"];
      upsertChart("c-scatter", {
        type: "scatter",
        data: {
          datasets: channels.map((ch, i) => ({
            label: ch,
            backgroundColor: palette[i % palette.length],
            data: withRomi.filter(d => d.Marketing_Channel === ch).map(d => ({ x: d.Amount_Spent, y: d.Revenue_Generated }))
          }))
        },
        options: {
          responsive: true, maintainAspectRatio: false,
          scales: {
            x: { title: { display: true, text: "Spend ($)" }, ticks: { callback: v => fmtCompactMoney(v) } },
            y: { title: { display: true, text: "Revenue ($)" }, ticks: { callback: v => fmtCompactMoney(v) } }
          }
        }
      });
      upsertChart("c-donut", {
        type: "doughnut",
        data: {
          labels: ["High Profit (ROMI >= 100%)", "Profitable (0% - 99%)", "Loss-Making (ROMI < 0%)"],
          datasets: [{ data: [highProf, midProf, lossCount], backgroundColor: ["#10B981", "#F59E0B", "#EF4444"] }]
        },
        options: { responsive: true, maintainAspectRatio: false }
      });
      upsertChart("c-romi-trend", {
        type: "line",
        data: { labels: months, datasets: [{ label: "ROMI (%)", data: mRomi, borderColor: "#0D9488", backgroundColor: "rgba(13,148,136,0.15)", fill: true, tension: 0.3 }] },
        options: { responsive: true, maintainAspectRatio: false }
      });
    }

    ["fStart", "fEnd", "fChannel", "fType", "fCampaign"].forEach(id => {
      document.getElementById(id).addEventListener("change", renderAll);
    });
    document.getElementById("resetBtn").addEventListener("click", () => {
      document.getElementById("fStart").value = dates[0];
      document.getElementById("fEnd").value = dates[dates.length - 1];
      document.getElementById("fChannel").value = "ALL";
      document.getElementById("fType").value = "ALL";
      document.getElementById("fCampaign").value = "ALL";
      renderAll();
    });

    renderAll();
  </script>
</body>
</html>
"""


def main() -> None:
    df = pd.read_csv(CLEAN_CSV)
    records = df.to_dict(orient="records")
    html = HTML_TEMPLATE.replace("__DATA_JSON__", json.dumps(records))
    os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Generated interactive HTML dashboard: {OUT_HTML}")


if __name__ == "__main__":
    main()
