"""
Build a genuinely interactive, fully Arabic, 3-tab Web Dashboard for ترحال كافيه.
- Clean white & blue UI chrome
- Distinct Tableau-style categorical color palette for categories, sections, payment methods, and products
- Live client-side filters (Date Range, Category, Product, Shift, Section, Metric Switcher)
- Clean pill-tab navigation:
    1. نظرة عامة (Main Sales & KPI Dashboard)
    2. المرتجعات والملغيات (Dedicated Returns Analysis Tab)
    3. عن محلل البيانات (Business-owner guide to Data Analytics & what we deliver)
"""
import json
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
CLEAN_CSV = BASE / "02_Cleaned_Data" / "tirhal_cafe_sales_clean.csv"
SUMMARY_JSON = BASE / "02_Cleaned_Data" / "cleaning_summary.json"
OUT_HTML = BASE / "06_Web_Dashboard" / "index.html"

df = pd.read_csv(CLEAN_CSV, encoding="utf-8-sig")
summary = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))

# Build compact row array for fast client-side filtering:
# [inv, date, month, hour, day_ar, shift, section, cashier, product, category, qty, total, cost, profit, payment, status, notes]
cols = [
    "رقم_الفاتورة", "التاريخ", "الشهر", "الساعة", "اليوم_عربي",
    "الوردية", "القسم", "اسم_الكاشير", "اسم_الصنف", "التصنيف",
    "الكمية", "الاجمالي_YER", "التكلفة_التقديرية_YER", "الربح_الجمالي_YER",
    "طريقة_الدفع", "حالة_الطلب", "ملاحظات",
]
df_exp = df[cols].copy()
df_exp["الساعة"] = df_exp["الساعة"].fillna(0).astype(int)
df_exp["الكمية"] = df_exp["الكمية"].fillna(0).astype(int)
df_exp["الاجمالي_YER"] = df_exp["الاجمالي_YER"].fillna(0).round(0).astype(int)
df_exp["التكلفة_التقديرية_YER"] = df_exp["التكلفة_التقديرية_YER"].fillna(0).round(0).astype(int)
df_exp["الربح_الجمالي_YER"] = df_exp["الربح_الجمالي_YER"].fillna(0).round(0).astype(int)
df_exp["ملاحظات"] = df_exp["ملاحظات"].fillna("").astype(str)

rows_compact = df_exp.values.tolist()

payload = {
    "summary": summary,
    "min_date": str(df["التاريخ"].min()),
    "max_date": str(df["التاريخ"].max()),
    "day_order": ["الأحد", "الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت"],
    "categories": sorted(df["التصنيف"].dropna().unique().tolist()),
    "products": sorted(df["اسم_الصنف"].dropna().unique().tolist()),
    "shifts": sorted(df["الوردية"].dropna().unique().tolist()),
    "sections": sorted(df["القسم"].dropna().unique().tolist()),
    "rows": rows_compact,
}

html = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ترحال كافيه | لوحة المبيعات والأداء</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
  <style>
    :root {
      --bg: #f8fafc;
      --card: #ffffff;
      --blue-soft: #eff6ff;
      --border: #e2e8f0;
      --border-blue: #bfdbfe;
      --text: #0f172a;
      --muted: #475569;
      --primary: #2563eb;
      --primary-dark: #1e3a8a;
      --teal: #0891b2;
      --danger: #dc2626;
      --radius: 14px;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      overflow-x: hidden;
      max-width: 100%;
    }
    body {
      font-family: 'Segoe UI', Tahoma, Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.6;
    }
    .topbar {
      background:
        linear-gradient(270deg, rgba(255,255,255,0.96) 0%, rgba(255,255,255,0.86) 50%, rgba(255,255,255,0.48) 100%),
        url('hero_coffee.jpg') left center / cover no-repeat;
      border-bottom: 1px solid var(--border-blue);
      padding: 18px 20px;
      position: sticky;
      top: 0;
      z-index: 50;
      box-shadow: 0 2px 12px rgba(15, 23, 42, 0.05);
    }
    .container { max-width: 1380px; margin: 0 auto; padding: 0 18px; }
    .topbar-inner {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 14px;
    }
    .brand h1 { font-size: 1.32rem; color: var(--primary-dark); font-weight: 800; }
    .brand p { font-size: 0.82rem; color: var(--muted); }

    /* Pill Navigation Bar (inspired by user reference) */
    .nav-pills {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      background: #f1f5f9;
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 4px;
    }
    .nav-pill {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      border: 1px solid transparent;
      background: transparent;
      color: var(--muted);
      font-family: inherit;
      font-size: 0.86rem;
      font-weight: 700;
      padding: 7px 16px;
      border-radius: 999px;
      cursor: pointer;
      transition: all 0.18s ease;
    }
    .nav-pill svg { width: 16px; height: 16px; stroke: currentColor; fill: none; stroke-width: 2; }
    .nav-pill:hover { color: var(--primary-dark); }
    .nav-pill.active {
      background: #eff6ff;
      color: var(--primary-dark);
      border-color: #7dd3fc;
      box-shadow: 0 1px 4px rgba(37, 99, 235, 0.12);
    }

    /* Language Segmented Toggle (AR | EN) */
    .topbar-controls {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
    }
    .lang-toggle {
      position: relative;
      display: inline-grid;
      grid-template-columns: 1fr 1fr;
      align-items: center;
      background: #f1f5f9;
      border: 1px solid var(--border-blue);
      border-radius: 999px;
      padding: 3px;
      width: 112px;
      height: 36px;
      cursor: pointer;
      user-select: none;
      direction: ltr;
    }
    .lang-thumb {
      position: absolute;
      top: 3px;
      left: 3px;
      width: calc(50% - 3px);
      height: calc(100% - 6px);
      border-radius: 999px;
      background: var(--primary);
      box-shadow: 0 2px 6px rgba(37, 99, 235, 0.28);
      transition: transform 0.24s cubic-bezier(0.4, 0, 0.2, 1);
      z-index: 0;
    }
    .lang-toggle[data-lang="en"] .lang-thumb {
      transform: translateX(100%);
    }
    .lang-btn {
      position: relative;
      z-index: 1;
      border: none;
      background: transparent;
      color: var(--muted);
      font-family: inherit;
      font-size: 0.78rem;
      font-weight: 800;
      height: 100%;
      border-radius: 999px;
      cursor: pointer;
      transition: color 0.2s ease;
    }
    .lang-toggle[data-lang="ar"] .lang-btn[data-set-lang="ar"],
    .lang-toggle[data-lang="en"] .lang-btn[data-set-lang="en"] {
      color: #ffffff;
    }

    /* LTR directional adjustments */
    [dir="ltr"] .kpi-val { text-align: left; }
    [dir="ltr"] table.heatmap th.r,
    [dir="ltr"] table.data-tbl th.r,
    [dir="ltr"] table.data-tbl td.r,
    [dir="ltr"] table.heatmap td.prod-name { text-align: left; }
    [dir="ltr"] .info-card { border-right: 1px solid var(--border); border-left: 4px solid var(--primary); }
    [dir="ltr"] .about-hero { border-right: 1px solid var(--border-blue); border-left: 5px solid var(--primary); }
    [dir="ltr"] .spy-rail a {
      padding: 6px 6px 6px 10px;
      border-right: none;
      border-left: 3px solid transparent;
      border-radius: 0 6px 6px 0;
    }
    [dir="ltr"] .spy-rail a[aria-current="location"] {
      border-left-color: var(--primary);
    }
    [dir="ltr"] .info-card ul { padding-right: 0; padding-left: 18px; }
    [dir="ltr"] .topbar {
      background:
        linear-gradient(90deg, rgba(255,255,255,0.96) 0%, rgba(255,255,255,0.86) 50%, rgba(255,255,255,0.48) 100%),
        url('hero_coffee.jpg') right center / cover no-repeat;
    }

    /* Filter Bar */
    .filters-card {
      background: var(--card);
      border: 1px solid var(--border-blue);
      border-radius: var(--radius);
      padding: 14px 16px;
      margin: 18px 0;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 10px;
      align-items: end;
      box-shadow: 0 1px 4px rgba(15, 23, 42, 0.03);
    }
    .f-group label {
      display: block;
      font-size: 0.76rem;
      font-weight: 700;
      color: var(--muted);
      margin-bottom: 4px;
    }
    .f-group select, .f-group input {
      width: 100%;
      padding: 7px 10px;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      font-family: inherit;
      font-size: 0.83rem;
      background: #ffffff;
      color: var(--text);
    }
    .f-group input[type="date"] {
      direction: ltr;
      text-align: left;
      font-variant-numeric: tabular-nums;
    }
    .date-wrap {
      position: relative;
      display: flex;
      align-items: center;
    }
    .date-wrap input[type="date"] {
      position: relative;
      z-index: 2;
      background: transparent;
      color: transparent;
      caret-color: transparent;
      cursor: pointer;
    }
    .date-wrap input[type="date"]::-webkit-datetime-edit,
    .date-wrap input[type="date"]::-webkit-datetime-edit-fields-wrapper,
    .date-wrap input[type="date"]::-webkit-datetime-edit-text,
    .date-wrap input[type="date"]::-webkit-datetime-edit-month-field,
    .date-wrap input[type="date"]::-webkit-datetime-edit-day-field,
    .date-wrap input[type="date"]::-webkit-datetime-edit-year-field {
      color: transparent;
    }
    .date-display {
      position: absolute;
      inset: 0;
      z-index: 1;
      display: flex;
      align-items: center;
      padding: 7px 12px 7px 38px;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      background: #ffffff;
      color: var(--text);
      font-size: 0.83rem;
      font-weight: 600;
      direction: ltr;
      text-align: left;
      font-variant-numeric: tabular-nums;
      pointer-events: none;
    }
    .date-wrap input[type="date"]:focus + .date-display {
      border-color: var(--primary);
      box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12);
    }
    .f-group select:focus, .f-group input:focus {
      outline: none;
      border-color: var(--primary);
      box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12);
    }
    .reset-btn {
      padding: 8px 14px;
      border: 1px solid var(--border-blue);
      background: var(--blue-soft);
      color: var(--primary-dark);
      border-radius: 8px;
      font-family: inherit;
      font-size: 0.83rem;
      font-weight: 700;
      cursor: pointer;
      height: 35px;
    }
    .reset-btn:hover { background: #dbeafe; }

    /* KPI Grid */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 13px;
      margin-bottom: 18px;
    }
    .kpi-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-top: 4px solid var(--primary);
      border-radius: 12px;
      padding: 15px 16px;
      box-shadow: 0 1px 4px rgba(15, 23, 42, 0.03);
    }
    .kpi-card.danger { border-top-color: var(--danger); }
    .kpi-label { font-size: 0.8rem; color: var(--muted); font-weight: 600; }
    .kpi-val {
      font-size: 1.42rem;
      font-weight: 800;
      color: var(--primary-dark);
      margin-top: 5px;
      direction: ltr;
      text-align: right;
    }
    .kpi-card.danger .kpi-val { color: #b91c1c; }
    .kpi-sub { font-size: 0.76rem; color: #0284c7; margin-top: 3px; font-weight: 600; }
    .kpi-card.danger .kpi-sub { color: #dc2626; }

    /* Charts Layout */
    .chart-grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; margin-bottom: 16px; }
    .chart-grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin-bottom: 16px; }
    .panel {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 18px;
      margin-bottom: 16px;
      box-shadow: 0 1px 4px rgba(15, 23, 42, 0.03);
    }
    .chart-grid-2 .panel, .chart-grid-3 .panel { margin-bottom: 0; }
    .panel-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 4px; }
    .panel h2 { font-size: 1.01rem; color: var(--primary-dark); }
    .panel .sub { font-size: 0.79rem; color: var(--muted); margin-bottom: 12px; }
    .tag {
      font-size: 0.72rem;
      font-weight: 700;
      color: var(--primary-dark);
      background: var(--blue-soft);
      border: 1px solid var(--border-blue);
      border-radius: 999px;
      padding: 2px 9px;
    }
    .chart-wrap { position: relative; height: 270px; }
    .chart-wrap.pie { height: 295px; }
    .chart-wrap.tall { height: 350px; }

    /* Category Legend Pill Strip */
    .legend-strip {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 14px;
      font-size: 0.8rem;
      color: var(--text);
    }
    .legend-item { display: inline-flex; align-items: center; gap: 6px; font-weight: 600; }
    .swatch { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }

    /* Heatmap & Data Tables */
    .table-wrap { overflow-x: auto; }
    table.heatmap, table.data-tbl { width: 100%; border-collapse: collapse; font-size: 0.82rem; min-width: 680px; }
    table.heatmap th, table.data-tbl th {
      background: var(--blue-soft);
      color: var(--primary-dark);
      font-weight: 700;
      padding: 9px 8px;
      border: 1px solid var(--border-blue);
      text-align: center;
    }
    table.heatmap th.r, table.data-tbl th.r { text-align: right; }
    table.heatmap td, table.data-tbl td { padding: 8px; border: 1px solid var(--border); text-align: center; }
    table.heatmap td.prod-name { text-align: right; font-weight: 600; background: #f8fafc; }
    table.data-tbl td.r { text-align: right; }
    table.data-tbl tbody tr:nth-child(even) { background: #f8fafc; }

    /* Report cards */
    .info-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 14px; }
    .info-card {
      background: #f8fafc;
      border: 1px solid var(--border);
      border-right: 4px solid var(--primary);
      border-radius: 10px;
      padding: 15px;
    }
    .info-card h3 { font-size: 0.96rem; color: var(--primary-dark); margin-bottom: 6px; }
    .info-card p, .info-card li { font-size: 0.85rem; color: var(--text); }
    .info-card ul { padding-right: 18px; }
    .about-hero {
      background: linear-gradient(135deg, #eff6ff 0%, #ffffff 70%);
      border: 1px solid var(--border-blue);
      border-right: 5px solid var(--primary);
      border-radius: var(--radius);
      padding: 22px 24px;
      margin-bottom: 16px;
    }
    .about-hero h2 { font-size: 1.25rem; color: var(--primary-dark); margin-bottom: 8px; }
    .about-hero p { font-size: 0.94rem; color: #1e293b; line-height: 1.8; }
    .step-badge {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 28px;
      height: 28px;
      border-radius: 50%;
      background: var(--primary);
      color: #ffffff;
      font-weight: 800;
      font-size: 0.84rem;
      margin-bottom: 8px;
    }
    .qa-list { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; }
    .qa-item {
      background: #ffffff;
      border: 1px solid var(--border);
      border-top: 3px solid #38bdf8;
      border-radius: 10px;
      padding: 13px 15px;
    }
    .qa-item strong { display: block; color: var(--primary-dark); font-size: 0.9rem; margin-bottom: 4px; }
    .qa-item span { font-size: 0.83rem; color: var(--muted); }

    .tab-pane { display: none; }
    .tab-pane.active { display: block; }

    /* Scrollspy (On-this-page sticky rail) */
    html { scroll-behavior: smooth; }
    .spy-target { scroll-margin-top: 105px; }
    .spy-layout {
      display: grid;
      grid-template-columns: 185px minmax(0, 1fr);
      gap: 20px;
      align-items: start;
    }
    .spy-rail {
      position: sticky;
      top: 96px;
      background: #ffffff;
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 12px;
      box-shadow: 0 1px 4px rgba(15, 23, 42, 0.03);
    }
    .spy-title {
      font-size: 0.76rem;
      font-weight: 800;
      color: var(--primary-dark);
      margin-bottom: 10px;
      padding-bottom: 6px;
      border-bottom: 1px solid var(--border);
    }
    .spy-rail a {
      display: block;
      font-size: 0.81rem;
      color: var(--muted);
      text-decoration: none;
      padding: 6px 10px 6px 6px;
      border-right: 3px solid transparent;
      border-radius: 6px 0 0 6px;
      margin-bottom: 2px;
      transition: all 0.16s ease;
    }
    .spy-rail a:hover {
      color: var(--primary-dark);
      background: #f1f5f9;
    }
    .spy-rail a[aria-current="location"] {
      color: var(--primary-dark);
      font-weight: 800;
      background: var(--blue-soft);
      border-right-color: var(--primary);
    }
    .spy-layout > * { min-width: 0; }
    .panel, .table-wrap { min-width: 0; max-width: 100%; }
    @media (max-width: 1024px) {
      .spy-layout { grid-template-columns: minmax(0, 1fr); }
      .spy-rail { display: none; }
    }
    footer {
      text-align: center;
      color: var(--muted);
      font-size: 0.8rem;
      border-top: 1px solid var(--border);
      padding: 16px;
      margin-top: 22px;
      background: #ffffff;
    }
    @media (max-width: 1000px) { .chart-grid-3 { grid-template-columns: 1fr; } }
    @media (max-width: 820px) { .chart-grid-2 { grid-template-columns: 1fr; } }
    @media (max-width: 600px) {
      .topbar { position: static; padding: 14px 12px; width: 100%; }
      .topbar .container { padding: 0; }
      .topbar-inner { flex-direction: column; align-items: stretch; gap: 10px; }
      .topbar-controls { flex-direction: column; align-items: stretch; gap: 8px; }
      .lang-toggle { align-self: flex-end; }
      [dir="rtl"] .lang-toggle { align-self: flex-start; }
      .nav-pills { width: 100%; justify-content: space-between; gap: 2px; padding: 3px; overflow: hidden; }
      .nav-pill { flex: 1 1 0; min-width: 0; justify-content: center; padding: 6px 4px; font-size: 0.7rem; gap: 4px; white-space: normal; line-height: 1.18; text-align: center; }
      .nav-pill svg { width: 13px; height: 13px; flex-shrink: 0; }
      .filters-card { grid-template-columns: repeat(2, minmax(0, 1fr)); padding: 12px; }
      .f-group, .date-wrap { min-width: 0; }
      .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
      .kpi-val { font-size: 1.12rem; word-break: break-word; }
      .panel { padding: 14px; }
      .chart-wrap { height: 240px; }
      .chart-wrap.pie { height: 260px; }
      .chart-wrap.tall { height: 320px; }
      .about-hero { padding: 16px; }
      .info-grid, .qa-list { grid-template-columns: 1fr; }
    }
    @media (max-width: 390px) {
      .filters-card { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <!-- Sticky Topbar with Pill Tabs -->
  <header class="topbar">
    <div class="container topbar-inner">
      <div class="brand">
        <h1 id="brandTitle">ترحال كافيه</h1>
        <p id="brandSubtitle">لوحة تحليل المبيعات والأداء التشغيلي | يناير – يونيو 2025</p>
        <div id="authorBadge" style="display:inline-flex;align-items:center;gap:6px;margin-top:6px;padding:3px 11px;border-radius:999px;background:#eff6ff;border:1px solid #bfdbfe;color:#1e3a8a;font-size:0.8rem;font-weight:800;">م/الحسن علي</div>
      </div>
      <div class="topbar-controls">
        <nav class="nav-pills" role="tablist" aria-label="أقسام اللوحة">
          <button class="nav-pill active" id="tabBtn-overview" onclick="switchTab('overview')">
            <svg viewBox="0 0 24 24"><path d="M3 10.5L12 3l9 7.5V21a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1v-10.5z"/></svg>
            <span id="navOverview">نظرة عامة</span>
          </button>
          <button class="nav-pill" id="tabBtn-returns" onclick="switchTab('returns')">
            <svg viewBox="0 0 24 24"><path d="M9 14L4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/></svg>
            <span id="navReturns">المرتجعات والملغيات</span>
          </button>
          <button class="nav-pill" id="tabBtn-reports" onclick="switchTab('reports')">
            <svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4 20c0-4 3.6-7 8-7s8 3 8 7"/></svg>
            <span id="navAbout">عن محلل البيانات</span>
          </button>
        </nav>
        <div class="lang-toggle" id="langToggle" data-lang="ar" role="group" aria-label="Language switch">
          <span class="lang-thumb" aria-hidden="true"></span>
          <button type="button" class="lang-btn" data-set-lang="ar" onclick="setLanguage('ar')">عربي</button>
          <button type="button" class="lang-btn" data-set-lang="en" onclick="setLanguage('en')">EN</button>
        </div>
      </div>
    </div>
  </header>

  <main class="container">
    <!-- Interactive Filter Bar (shared across Overview & Returns) -->
    <section class="filters-card" id="filterBar">
      <div class="f-group">
        <label for="fMetric">اختر المعيار</label>
        <select id="fMetric">
          <option value="sales">المبيعات (ر.ي)</option>
          <option value="units">الكميات (وحدة)</option>
        </select>
      </div>
      <div class="f-group">
        <label for="fCategory">التصنيف</label>
        <select id="fCategory"><option value="ALL">الكل</option></select>
      </div>
      <div class="f-group">
        <label for="fProduct">اسم الصنف</label>
        <select id="fProduct"><option value="ALL">الكل</option></select>
      </div>
      <div class="f-group">
        <label for="fShift">الوردية</label>
        <select id="fShift"><option value="ALL">الكل</option></select>
      </div>
      <div class="f-group">
        <label for="fSection">القسم</label>
        <select id="fSection"><option value="ALL">الكل</option></select>
      </div>
      <div class="f-group">
        <label for="fFrom">من تاريخ</label>
        <div class="date-wrap">
          <input type="date" id="fFrom" lang="en" />
          <span class="date-display" id="fFromDisp"></span>
        </div>
      </div>
      <div class="f-group">
        <label for="fTo">إلى تاريخ</label>
        <div class="date-wrap">
          <input type="date" id="fTo" lang="en" />
          <span class="date-display" id="fToDisp"></span>
        </div>
      </div>
      <div class="f-group">
        <button class="reset-btn" onclick="resetFilters()">إعادة ضبط الفلاتر</button>
      </div>
    </section>

    <!-- TAB 1: OVERVIEW -->
    <div class="tab-pane active" id="pane-overview">
      <div class="spy-layout">
        <nav class="spy-rail" aria-label="في هذه الصفحة">
          <div class="spy-title">في هذه الصفحة</div>
          <a href="#ov-kpis" aria-current="location">المؤشرات الرئيسية</a>
          <a href="#ov-monthly">الاتجاه الشهري</a>
          <a href="#ov-hour">الأداء حسب الساعة</a>
          <a href="#ov-shares">الحصص النسبية</a>
          <a href="#ov-products">الأداء حسب الصنف</a>
          <a href="#ov-heatmap">مصفوفة الأسبوع</a>
        </nav>
        <div>
          <section class="kpi-grid spy-target" id="ov-kpis"><div id="overviewKpis" style="display:contents;"></div></section>

          <div class="legend-strip" id="catLegend"></div>

          <section class="chart-grid-2 spy-target" id="ov-monthly">
            <div class="panel">
              <div class="panel-head"><h2>الاتجاه الشهري</h2><span class="tag" data-mtag>المبيعات</span></div>
              <p class="sub">تطور الأداء عبر الأشهر وفق الفلاتر المحددة</p>
              <div class="chart-wrap"><canvas id="monthlyChart"></canvas></div>
            </div>
            <div class="panel">
              <div class="panel-head"><h2>الأداء حسب أيام الأسبوع</h2><span class="tag" data-mtag>المبيعات</span></div>
              <p class="sub">مرتبة من الأحد إلى السبت</p>
              <div class="chart-wrap"><canvas id="dayChart"></canvas></div>
            </div>
          </section>

          <section class="panel spy-target" id="ov-hour" style="margin-top:16px;">
            <div class="panel-head"><h2>الأداء حسب الساعة (مع الوردية)</h2><span class="tag" data-mtag>المبيعات</span></div>
            <p class="sub">مرّر المؤشر فوق أي ساعة لعرض القيمة والوردية التشغيلية</p>
            <div class="chart-wrap"><canvas id="hourChart"></canvas></div>
          </section>

          <section class="chart-grid-3 spy-target" id="ov-shares">
            <div class="panel">
              <div class="panel-head"><h2>حصة التصنيفات</h2><span class="tag" data-mtag>المبيعات</span></div>
              <p class="sub">ألوان مميزة لكل تصنيف منتج</p>
              <div class="chart-wrap pie"><canvas id="catPie"></canvas></div>
            </div>
            <div class="panel">
              <div class="panel-head"><h2>حصة الأقسام</h2><span class="tag" data-mtag>المبيعات</span></div>
              <p class="sub">نسبة التوزيع حسب قسم الجلوس / الطلب</p>
              <div class="chart-wrap pie"><canvas id="secPie"></canvas></div>
            </div>
            <div class="panel">
              <div class="panel-head"><h2>طرق الدفع</h2><span class="tag" data-mtag>المبيعات</span></div>
              <p class="sub">نقدي مقابل تحويل بنكي</p>
              <div class="chart-wrap pie"><canvas id="payPie"></canvas></div>
            </div>
          </section>

          <section class="panel spy-target" id="ov-products" style="margin-top:16px;">
            <div class="panel-head"><h2>الأداء حسب الصنف</h2><span class="tag" data-mtag>المبيعات</span></div>
            <p class="sub">مرتب تنازلياً وملون حسب تصنيف كل صنف</p>
            <div class="chart-wrap tall"><canvas id="prodChart"></canvas></div>
          </section>

          <section class="panel spy-target" id="ov-heatmap">
            <div class="panel-head"><h2>أعلى 10 أصناف × أيام الأسبوع</h2><span class="tag" data-mtag>المبيعات</span></div>
            <p class="sub">جدول تمييز حراري يوضح ذروة كل صنف خلال الأسبوع</p>
            <div class="table-wrap"><table class="heatmap" id="heatmapTbl"></table></div>
          </section>
        </div>
      </div>
    </div>

    <!-- TAB 2: RETURNS & CANCELLATIONS -->
    <div class="tab-pane" id="pane-returns">
      <div class="spy-layout">
        <nav class="spy-rail" aria-label="في هذه الصفحة">
          <div class="spy-title">في هذه الصفحة</div>
          <a href="#ret-kpis" aria-current="location">ملخص المرتجعات</a>
          <a href="#ret-charts">التحليل حسب التصنيف والصنف</a>
          <a href="#ret-table">جدول الفواتير المرتجعة</a>
        </nav>
        <div>
          <section class="kpi-grid spy-target" id="ret-kpis"><div id="returnsKpis" style="display:contents;"></div></section>

          <section class="chart-grid-2 spy-target" id="ret-charts">
            <div class="panel">
              <div class="panel-head"><h2>المرتجعات حسب التصنيف</h2><span class="tag">القيمة (ر.ي)</span></div>
              <p class="sub">إجمالي قيمة المرتجعات والملغيات لكل تصنيف</p>
              <div class="chart-wrap"><canvas id="retCatChart"></canvas></div>
            </div>
            <div class="panel">
              <div class="panel-head"><h2>المرتجعات حسب الصنف</h2><span class="tag">القيمة (ر.ي)</span></div>
              <p class="sub">توزيع قيمة المرتجعات والملغيات حسب كل منتج</p>
              <div class="chart-wrap tall"><canvas id="retProdChart"></canvas></div>
            </div>
          </section>

          <section class="panel spy-target" id="ret-table" style="margin-top:16px;">
            <div class="panel-head"><h2>تفاصيل الفواتير المرتجعة والملغاة</h2><span class="tag" id="retCountTag">0 عملية</span></div>
            <p class="sub">تعرض الصنف، الكمية، القيمة، التاريخ، وحالة الطلب</p>
            <div class="table-wrap">
              <table class="data-tbl" id="returnsTbl"></table>
            </div>
          </section>
        </div>
      </div>
    </div>

    <!-- TAB 3: ABOUT THE DATA ANALYST (FOR BUSINESS OWNERS) -->
    <div class="tab-pane" id="pane-reports">
      <div class="spy-layout">
        <nav class="spy-rail" aria-label="في هذه الصفحة">
          <div class="spy-title">في هذه الصفحة</div>
          <a href="#ab-who" aria-current="location">من هو محلل البيانات؟</a>
          <a href="#ab-value">كيف يساعد عملك؟</a>
          <a href="#ab-questions">أسئلة نجيب عليها</a>
          <a href="#ab-process">خطوات العمل</a>
          <a href="#ab-deliverables">ماذا تستلم؟</a>
        </nav>
        <div>
          <section class="about-hero spy-target" id="ab-who">
            <h2>من هو محلل البيانات؟ وما هو دوره في عملك؟</h2>
            <p>
              <strong>محلل البيانات (Data Analyst)</strong> هو الشخص الذي يحوّل أرقام الفواتير، المبيعات اليومية، المصروفات، وسجلات العملاء المتفرقة إلى <strong>صورة واضحة وقرارات عملية</strong> تساعدك على تنمية مشروعك بثقة.
              بدلاً من الاعتماد على التخمين أو مراجعة مئات الصفوف في الجداول، يمنحك محلل البيانات إجابات دقيقة ومباشرة على كل ما يخص أداء عملك، ويكشف لك <strong>أين تربح فعلياً، وأين تخسر، وأين توجد فرص النمو.</strong>
            </p>
          </section>

          <section class="panel spy-target" id="ab-value">
            <h2 style="margin-bottom:6px;">ماذا يقدم محلل البيانات وكيف يضيف قيمة لمشروعك؟</h2>
            <p class="sub">تحليل البيانات ليس مجرد رسوم بيانية، بل أداة عملية لتحسين الأرباح وتقليل الهدر وتنظيم التشغيل.</p>
            <div class="info-grid">
              <div class="info-card">
                <h3>1. وضوح الأرباح والأداء الحقيقي</h3>
                <p>يميز بين الأصناف التي <strong>تُباع كثيراً</strong> والأصناف التي <strong>تحقق أعلى ربح فعلي</strong>، مما يساعدك على التركيز على المنتجات الأكثر عائداً وتطويرها.</p>
              </div>
              <div class="info-card">
                <h3>2. تنظيم أوقات الذروة والتشغيل</h3>
                <p>يحدد الساعات والأيام الأكثر ازدحاماً والأوقات الهادئة، لتوزّع الموظفين والورديات والمواد الخام بشكل أذكى وتقلل أوقات انتظار العملاء.</p>
              </div>
              <div class="info-card">
                <h3>3. اكتشاف الأخطاء والمرتجعات مبكراً</h3>
                <p>يكشف التكرارات، الأخطاء الحسابية في الفواتير، الفروقات في الأسعار، وأسباب المرتجعات أو الإلغاءات قبل أن تتراكم وتؤثر على أرباحك.</p>
              </div>
              <div class="info-card">
                <h3>4. قرارات تسعير وعروض مبنية على أرقام</h3>
                <p>يساعدك في تصميم عروض وباقات (Bundles) ذكية مبنية على سلوك العملاء الحقيقي لرفع متوسط قيمة الفاتورة دون الإضرار بهامش الربح.</p>
              </div>
            </div>
          </section>

          <section class="panel spy-target" id="ab-questions">
            <h2 style="margin-bottom:6px;">استفسارات نجيب عليها مباشرة من بياناتك</h2>
            <p class="sub">كل سؤال تجاري مهم لديك يمكن تحويله إلى مؤشر واضح وإجابة موثوقة بالأرقام.</p>
            <div class="qa-list">
              <div class="qa-item">
                <strong>ما هي أفضل المنتجات والتصنيفات ربحيةً؟</strong>
                <span>تعرف على الأصناف التي تقود الدخل والأرباح مقابل الأصناف ضعيفة الأداء.</span>
              </div>
              <div class="qa-item">
                <strong>متى تكون ذروة المبيعات خلال اليوم والأسبوع؟</strong>
                <span>مقارنة دقيقة بين الساعات والأيام والورديات الصباحية والمسائية.</span>
              </div>
              <div class="qa-item">
                <strong>كيف تتطور المبيعات من شهر لآخر؟</strong>
                <span>متابعة النمو، التراجع، والمواسم لاتخاذ قرارات سريعة في الوقت المناسب.</span>
              </div>
              <div class="qa-item">
                <strong>ما هي أكثر الأقسام أو قنوات البيع تحقيقاً للدخل؟</strong>
                <span>مقارنة بين العوائل، الأفراد، السفري، أو الحجوزات المسبقة لتوجيه التسويق بدقة.</span>
              </div>
              <div class="qa-item">
                <strong>أين تحدث المرتجعات أو الملغيات؟</strong>
                <span>تتبع قيمة المرتجعات ونسبتها وأسبابها وتوزيعها حسب التصنيف والموظف.</span>
              </div>
              <div class="qa-item">
                <strong>كم ينفق العميل في المتوسط داخل الفاتورة؟</strong>
                <span>مراقبة متوسط قيمة الطلب (AOV) وعدد القطع لكل فاتورة لقياس نجاح العروض.</span>
              </div>
            </div>
          </section>

          <section class="panel spy-target" id="ab-process">
            <h2 style="margin-bottom:6px;">كيف نعمل معاً؟ (خطوات التحليل)</h2>
            <p class="sub">منهجية واضحة وبسيطة لا تتطلب منك أي خلفية تقنية.</p>
            <div class="info-grid">
              <div class="info-card">
                <div class="step-badge">1</div>
                <h3>فهم الهدف والأسئلة</h3>
                <p>نبدأ بجلسة سريعة لفهم طبيعة نشاطك وأهم الأسئلة أو المشاكل التي تبحث عن إجابة لها.</p>
              </div>
              <div class="info-card">
                <div class="step-badge">2</div>
                <h3>تنظيف البيانات وتجهيزها</h3>
                <p>نراجع ملفات المبيعات (Excel أو نظام الكاشير)، ونعالج التكرارات والأخطاء الحسابية والأسماء غير الموحدة لضمان دقة النتائج.</p>
              </div>
              <div class="info-card">
                <div class="step-badge">3</div>
                <h3>التحليل وبناء اللوحة التفاعلية</h3>
                <p>نحوّل البيانات إلى لوحة تحكم سهلة الاستخدام بفلاتر تفاعلية يمكنك تصفحها من الجوال أو الكمبيوتر في أي وقت.</p>
              </div>
              <div class="info-card">
                <div class="step-badge">4</div>
                <h3>تقرير تنفيذي وتوصيات عملية</h3>
                <p>نقدّم ملخصاً واضحاً بلغة الأعمال يشرح أهم النتائج مع خطوات عملية قابلة للتطبيق مباشرةً في مشروعك.</p>
              </div>
            </div>
          </section>

          <section class="panel spy-target" id="ab-deliverables">
            <h2 style="margin-bottom:6px;">ماذا تستلم كصاحب عمل؟</h2>
            <p class="sub">مخرجات جاهزة للاستخدام المباشر في متابعة عملك واتخاذ قراراتك.</p>
            <div class="info-grid">
              <div class="info-card">
                <h3>لوحة تحكم تفاعلية</h3>
                <p>واجهة عربية واضحة تعرض المؤشرات الرئيسية والرسوم البيانية مع إمكانية التصفية حسب التاريخ، الصنف، التصنيف، الوردية، أو القسم.</p>
              </div>
              <div class="info-card">
                <h3>ملف بيانات نظيف وموثّق</h3>
                <p>نسخة منظمة وخالية من التكرارات والأخطاء، جاهزة للرجوع إليها في أي وقت أو البناء عليها لاحقاً.</p>
              </div>
              <div class="info-card">
                <h3>تقرير واضح وتوصيات قابلة للتنفيذ</h3>
                <p>إجابات مباشرة على استفساراتك التجارية مع توصيات عملية لزيادة المبيعات، تحسين الهامش، وتقليل الهدر.</p>
              </div>
            </div>
            <p style="margin-top:14px;font-size:0.86rem;color:#475569;text-align:center;">
              إعداد وتصميم التحليل: <strong style="color:#1e3a8a;">م/الحسن علي</strong> — محلل بيانات
            </p>
          </section>
        </div>
      </div>
    </div>
  </main>

  <footer id="footerText">
    ترحال كافيه — لوحة تحليلية تفاعلية | <strong style="color:#1e3a8a;">م/الحسن علي</strong>
  </footer>

  <script>
    const P = __PAYLOAD__;
    // Indices in each row:
    // 0:inv, 1:date, 2:month, 3:hour, 4:day_ar, 5:shift, 6:section, 7:cashier,
    // 8:product, 9:category, 10:qty, 11:total, 12:cost, 13:profit, 14:payment, 15:status, 16:notes

    let CURRENT_LANG = localStorage.getItem('tirhal_lang') === 'en' ? 'en' : 'ar';
    let CURRENT_TAB = 'overview';

    const DATA_EN = {
      categories: {
        'حلويات ومخبوزات': 'Sweets & Bakery',
        'قهوة ساخنة': 'Hot Coffee',
        'مشروبات باردة': 'Cold Drinks',
        'مناسبات وحجز مسبق': 'Events & Pre-orders',
        'موالح وفطور': 'Savory & Breakfast',
      },
      sections: {
        'الطابق العلوي (عوائل)': 'Families Section',
        'الطابق الأرضي (أفراد)': 'Singles Section',
        'سفري (Takeaway)': 'Takeaway',
        'حجز مسبق / مناسبات': 'Pre-order / Events',
        'غير محدد': 'Unspecified',
      },
      shifts: { 'صباحي': 'Morning', 'مسائي': 'Evening', 'غير محدد': 'Unspecified' },
      payments: { 'نقدي': 'Cash', 'تحويل بنكي': 'Bank Transfer', 'غير محدد': 'Unspecified' },
      days: {
        'الأحد': 'Sun', 'الاثنين': 'Mon', 'الثلاثاء': 'Tue', 'الأربعاء': 'Wed',
        'الخميس': 'Thu', 'الجمعة': 'Fri', 'السبت': 'Sat',
      },
      status: { 'مكتمل': 'Completed', 'ملغي / مرتجع': 'Cancelled / Returned' },
      products: {
        'V60 قهوة مقطرة': 'V60 Pour-Over Coffee',
        'آيس لاتيه سبانش (Spanish Latte)': 'Iced Spanish Latte',
        'بوكس ميني كوكيز (20 قطعة)': 'Mini Cookies Box (20 pcs)',
        'بيتزا': 'Pizza',
        'تشيز كيك أوريو': 'Oreo Cheesecake',
        'تشيز كيك لوتس': 'Lotus Cheesecake',
        'شاي أحمر': 'Black Tea',
        'شاي حليب': 'Milk Tea',
        'شاي ليمون': 'Lemon Tea',
        'فوتشيني كريب': 'Fettuccine Crepe',
        'كابتشينو (Cappuccino)': 'Cappuccino',
        'كافيه موكا (Cafe Mocha)': 'Cafe Mocha',
        'كرنشو شوكلت': 'Cruncho Chocolate',
        'كورتادو': 'Cortado',
        'كوكيز (Cookies)': 'Cookies',
        'كيكة مناسبات / تخرج': 'Events / Graduation Cake',
        'لاتيه (Latte)': 'Latte',
        'موهيتو (Mojito)': 'Mojito',
        'وجبة فطور صباحي': 'Morning Breakfast Meal',
        'غير محدد': 'Unspecified',
      },
    };

    const tr = (group, val) => (CURRENT_LANG === 'en' && DATA_EN[group] && DATA_EN[group][val]) ? DATA_EN[group][val] : val;

    const I18N = {
      ar: {
        pageTitle: 'ترحال كافيه | لوحة المبيعات والأداء',
        brand: 'ترحال كافيه',
        subtitle: 'لوحة تحليل المبيعات والأداء التشغيلي | يناير – يونيو 2025',
        author: 'م/الحسن علي',
        navOverview: 'نظرة عامة',
        navReturns: 'المرتجعات والملغيات',
        navAbout: 'عن محلل البيانات',
        fMetric: 'اختر المعيار',
        optSales: 'المبيعات (ر.ي)',
        optUnits: 'الكميات (وحدة)',
        fCategory: 'التصنيف',
        fProduct: 'اسم الصنف',
        fShift: 'الوردية',
        fSection: 'القسم',
        fFrom: 'من تاريخ',
        fTo: 'إلى تاريخ',
        all: 'الكل',
        reset: 'إعادة ضبط الفلاتر',
        curr: 'ر.ي',
        unit: 'وحدة',
        mSales: 'المبيعات',
        mUnits: 'الكميات',
        mSalesFull: 'المبيعات (ر.ي)',
        mUnitsFull: 'الكميات (وحدة)',
        ovKpis: 'المؤشرات الرئيسية',
        ovMonthly: 'الاتجاه الشهري',
        ovMonthlySub: 'تطور الأداء عبر الأشهر وفق الفلاتر المحددة',
        ovDay: 'الأداء حسب أيام الأسبوع',
        ovDaySub: 'مرتبة من الأحد إلى السبت',
        ovHour: 'الأداء حسب الساعة (مع الوردية)',
        ovHourSub: 'مرّر المؤشر فوق أي ساعة لعرض القيمة والوردية التشغيلية',
        ovShares: 'الحصص النسبية',
        ovCatPie: 'حصة التصنيفات',
        ovCatPieSub: 'ألوان مميزة لكل تصنيف منتج',
        ovSecPie: 'حصة الأقسام',
        ovSecPieSub: 'نسبة التوزيع حسب قسم الجلوس / الطلب',
        ovPayPie: 'طرق الدفع',
        ovPayPieSub: 'نقدي مقابل تحويل بنكي',
        ovProd: 'الأداء حسب الصنف',
        ovProdSub: 'مرتب تنازلياً وملون حسب تصنيف كل صنف',
        ovHeat: 'أعلى 10 أصناف × أيام الأسبوع',
        ovHeatSub: 'جدول تمييز حراري يوضح ذروة كل صنف خلال الأسبوع',
        retKpis: 'ملخص المرتجعات',
        retCharts: 'التحليل حسب التصنيف والصنف',
        retCat: 'المرتجعات حسب التصنيف',
        retCatSub: 'إجمالي قيمة المرتجعات والملغيات لكل تصنيف',
        retProd: 'المرتجعات حسب الصنف',
        retProdSub: 'توزيع قيمة المرتجعات والملغيات حسب كل منتج',
        retTable: 'تفاصيل الفواتير المرتجعة والملغاة',
        retTableSub: 'تعرض الصنف، الكمية، القيمة، التاريخ، وحالة الطلب',
        retOps: 'عملية',
        retEmpty: 'لا توجد مرتجعات أو ملغيات مطابقة للفلاتر الحالية.',
        tblHeaders: ['رقم الفاتورة','التاريخ','الوردية','اسم الصنف','التصنيف','الكمية','القيمة (ر.ي)','الحالة'],
        onThisPage: 'في هذه الصفحة',
        footer: 'ترحال كافيه — لوحة تحليلية تفاعلية | <strong style="color:#1e3a8a;">م/الحسن علي</strong>',
      },
      en: {
        pageTitle: 'Tirhal Cafe | Sales & Performance Dashboard',
        brand: 'Tirhal Cafe',
        subtitle: 'Sales & Operational Performance Dashboard | Jan – Jun 2025',
        author: 'Eng. Alhassan Ali',
        navOverview: 'Overview',
        navReturns: 'Returns & Cancellations',
        navAbout: 'About Data Analyst',
        fMetric: 'Metric',
        optSales: 'Sales (YER)',
        optUnits: 'Units Sold',
        fCategory: 'Category',
        fProduct: 'Product',
        fShift: 'Shift',
        fSection: 'Section',
        fFrom: 'From Date',
        fTo: 'To Date',
        all: 'All',
        reset: 'Reset Filters',
        curr: 'YER',
        unit: 'units',
        mSales: 'Sales',
        mUnits: 'Units',
        mSalesFull: 'Sales (YER)',
        mUnitsFull: 'Units Sold',
        ovKpis: 'Key Metrics',
        ovMonthly: 'Monthly Trend',
        ovMonthlySub: 'Performance over time based on selected filters',
        ovDay: 'Performance by Day of Week',
        ovDaySub: 'Ordered from Sunday to Saturday',
        ovHour: 'Performance by Hour (with Shift)',
        ovHourSub: 'Hover over any hour to see the value and operating shift',
        ovShares: 'Relative Shares',
        ovCatPie: 'Category Share',
        ovCatPieSub: 'Distinct color for each product category',
        ovSecPie: 'Section Share',
        ovSecPieSub: 'Distribution across seating / order sections',
        ovPayPie: 'Payment Methods',
        ovPayPieSub: 'Cash vs. Bank Transfer',
        ovProd: 'Performance by Product',
        ovProdSub: 'Sorted descending and colored by product category',
        ovHeat: 'Top 10 Products × Day of Week',
        ovHeatSub: 'Heatmap highlighting each product’s peak day',
        retKpis: 'Returns Summary',
        retCharts: 'Analysis by Category & Product',
        retCat: 'Returns by Category',
        retCatSub: 'Total value of returns and cancellations per category',
        retProd: 'Returns by Product',
        retProdSub: 'Distribution of returns and cancellations by product',
        retTable: 'Returned & Cancelled Invoice Details',
        retTableSub: 'Shows product, quantity, value, date, and order status',
        retOps: 'records',
        retEmpty: 'No returns or cancellations match the current filters.',
        tblHeaders: ['Invoice #','Date','Shift','Product','Category','Qty','Value (YER)','Status'],
        onThisPage: 'On this page',
        footer: 'Tirhal Cafe — Interactive Analytics Dashboard | <strong style="color:#1e3a8a;">Eng. Alhassan Ali</strong>',
      }
    };

    const ABOUT_EN = `
      <div class="spy-layout">
        <nav class="spy-rail" aria-label="On this page">
          <div class="spy-title">On this page</div>
          <a href="#ab-who" aria-current="location">Who is a Data Analyst?</a>
          <a href="#ab-value">How We Add Value</a>
          <a href="#ab-questions">Questions We Answer</a>
          <a href="#ab-process">How We Work</a>
          <a href="#ab-deliverables">What You Receive</a>
        </nav>
        <div>
          <section class="about-hero spy-target" id="ab-who">
            <h2>Who is a Data Analyst? And what is their role?</h2>
            <p>
              A <strong>Data Analyst</strong> transforms scattered invoices, daily sales, expenses, and customer records into a <strong>clear picture and actionable decisions</strong> that help you grow your business with confidence.
              Instead of guessing or scanning hundreds of spreadsheet rows, you get accurate answers showing <strong>where you truly earn, where you lose, and where growth opportunities lie.</strong>
            </p>
          </section>
          <section class="panel spy-target" id="ab-value">
            <h2 style="margin-bottom:6px;">How a Data Analyst Adds Value to Your Business</h2>
            <p class="sub">Data analytics is not just charts—it is a practical tool to boost profit, cut waste, and streamline operations.</p>
            <div class="info-grid">
              <div class="info-card"><h3>1. True Profit & Product Clarity</h3><p>Separates items that <strong>sell frequently</strong> from items that <strong>generate the highest profit</strong>, so you can focus on your strongest earners.</p></div>
              <div class="info-card"><h3>2. Peak Hours & Shift Planning</h3><p>Identifies busy hours and slow periods so you can schedule staff and prep inventory smarter and reduce customer wait times.</p></div>
              <div class="info-card"><h3>3. Early Error & Return Detection</h3><p>Catches duplicate invoices, calculation errors, pricing mismatches, and return drivers before they quietly erode profit.</p></div>
              <div class="info-card"><h3>4. Data-Backed Pricing & Bundles</h3><p>Helps design smart bundles and promotions based on real customer behavior to raise average order value without hurting margins.</p></div>
            </div>
          </section>
          <section class="panel spy-target" id="ab-questions">
            <h2 style="margin-bottom:6px;">Business Questions We Answer From Your Data</h2>
            <p class="sub">Every key business question can be turned into a reliable, number-backed answer.</p>
            <div class="qa-list">
              <div class="qa-item"><strong>Which products & categories earn the most?</strong><span>Spot top profit drivers versus underperforming items.</span></div>
              <div class="qa-item"><strong>When are daily & weekly sales peaks?</strong><span>Clear comparison across hours, weekdays, and shifts.</span></div>
              <div class="qa-item"><strong>How are sales trending month by month?</strong><span>Track growth, dips, and seasonality early.</span></div>
              <div class="qa-item"><strong>Which sections or channels drive revenue?</strong><span>Compare families, singles, takeaway, and pre-orders.</span></div>
              <div class="qa-item"><strong>Where do returns and cancellations happen?</strong><span>Monitor return value, rate, category, and cashier.</span></div>
              <div class="qa-item"><strong>How much does a customer spend per order?</strong><span>Track AOV and items per order to measure promotions.</span></div>
            </div>
          </section>
          <section class="panel spy-target" id="ab-process">
            <h2 style="margin-bottom:6px;">How We Work Together</h2>
            <p class="sub">A clear, simple process requiring no technical background from you.</p>
            <div class="info-grid">
              <div class="info-card"><div class="step-badge">1</div><h3>Understand Goals & Questions</h3><p>We align on your business context and the key questions you want answered.</p></div>
              <div class="info-card"><div class="step-badge">2</div><h3>Clean & Prepare Data</h3><p>We review sales files (Excel or POS exports), removing duplicates, math errors, and inconsistent naming.</p></div>
              <div class="info-card"><div class="step-badge">3</div><h3>Analyze & Build Dashboard</h3><p>We turn your data into an easy-to-use interactive dashboard accessible on mobile or desktop.</p></div>
              <div class="info-card"><div class="step-badge">4</div><h3>Executive Report & Actions</h3><p>We deliver a concise summary in business language with practical next steps.</p></div>
            </div>
          </section>
          <section class="panel spy-target" id="ab-deliverables">
            <h2 style="margin-bottom:6px;">What You Receive</h2>
            <p class="sub">Ready-to-use deliverables for tracking performance and making decisions.</p>
            <div class="info-grid">
              <div class="info-card"><h3>Interactive Dashboard</h3><p>Clean dashboard with filters by date, product, category, shift, and section.</p></div>
              <div class="info-card"><h3>Clean, Documented Dataset</h3><p>Organized, deduplicated file ready for future tracking or reporting.</p></div>
              <div class="info-card"><h3>Clear Report & Recommendations</h3><p>Direct answers to your business questions with actionable improvements.</p></div>
            </div>
            <p style="margin-top:14px;font-size:0.86rem;color:#475569;text-align:center;">
              Prepared by: <strong style="color:#1e3a8a;">Eng. Alhassan Ali</strong> — Data Analyst
            </p>
          </section>
        </div>
      </div>`;
    const ABOUT_AR = document.getElementById('pane-reports').innerHTML;

    // Distinct Tableau-style categorical colors (matching user screenshot)
    const CAT_COLORS = {
      'حلويات ومخبوزات': '#4e79a7',
      'قهوة ساخنة': '#f28e2b',
      'مشروبات باردة': '#e15759',
      'مناسبات وحجز مسبق': '#76b7b2',
      'موالح وفطور': '#59a14f',
    };
    const SEC_COLORS = ['#4e79a7', '#f28e2b', '#e15759', '#76b7b2', '#9c755f', '#59a14f'];
    const PAY_COLORS = ['#4e79a7', '#f28e2b', '#76b7b2'];
    const EXTRA_COLORS = ['#4e79a7','#f28e2b','#e15759','#76b7b2','#59a14f','#edc948','#b07aa1','#ff9da7','#9c755f','#bab0ac'];

    const fmt = n => Number(n).toLocaleString('en-US');
    const compactTick = v => {
      const n = Number(v);
      const abs = Math.abs(n);
      if (abs >= 1000000) return (n / 1000000).toFixed(abs % 1000000 === 0 ? 0 : 1) + 'M';
      if (abs >= 1000) return (n / 1000).toFixed(abs % 1000 === 0 ? 0 : 1) + 'K';
      return n;
    };
    const charts = {};
    function destroyChart(k) { if (charts[k]) { charts[k].destroy(); charts[k] = null; } }

    // Populate filter dropdowns
    function fillSelect(id, items) {
      const sel = document.getElementById(id);
      items.forEach(v => {
        const opt = document.createElement('option');
        opt.value = v; opt.textContent = v;
        sel.appendChild(opt);
      });
    }
    fillSelect('fCategory', P.categories);
    fillSelect('fProduct', P.products);
    fillSelect('fShift', P.shifts);
    fillSelect('fSection', P.sections);
    function syncDateDisplays() {
      const f = document.getElementById('fFrom').value || P.min_date;
      const t = document.getElementById('fTo').value || P.max_date;
      const fDisp = document.getElementById('fFromDisp');
      const tDisp = document.getElementById('fToDisp');
      if (fDisp) fDisp.textContent = f;
      if (tDisp) tDisp.textContent = t;
    }

    document.getElementById('fFrom').value = P.min_date;
    document.getElementById('fTo').value = P.max_date;
    syncDateDisplays();

    // Category color legend
    document.getElementById('catLegend').innerHTML = P.categories.map(c =>
      `<span class="legend-item"><span class="swatch" style="background:${CAT_COLORS[c] || '#64748b'}"></span>${c}</span>`
    ).join('');

    // Wire filter events
    ['fMetric','fCategory','fProduct','fShift','fSection','fFrom','fTo'].forEach(id => {
      document.getElementById(id).addEventListener('change', () => { syncDateDisplays(); refreshAll(); });
    });

    function resetFilters() {
      document.getElementById('fMetric').value = 'sales';
      document.getElementById('fCategory').value = 'ALL';
      document.getElementById('fProduct').value = 'ALL';
      document.getElementById('fShift').value = 'ALL';
      document.getElementById('fSection').value = 'ALL';
      document.getElementById('fFrom').value = P.min_date;
      document.getElementById('fTo').value = P.max_date;
      syncDateDisplays();
      refreshAll();
      initScrollspy('pane-' + CURRENT_TAB);
    }

    function setLanguage(lang) {
      CURRENT_LANG = lang === 'en' ? 'en' : 'ar';
      localStorage.setItem('tirhal_lang', CURRENT_LANG);
      applyStaticLanguage();
      refreshAll();
      initScrollspy('pane-' + CURRENT_TAB);
    }

    function applyStaticLanguage() {
      const t = I18N[CURRENT_LANG];
      document.documentElement.lang = CURRENT_LANG;
      document.documentElement.dir = CURRENT_LANG === 'ar' ? 'rtl' : 'ltr';
      document.title = t.pageTitle;
      const toggle = document.getElementById('langToggle');
      if (toggle) toggle.setAttribute('data-lang', CURRENT_LANG);

      document.getElementById('brandTitle').textContent = t.brand;
      document.getElementById('brandSubtitle').textContent = t.subtitle;
      document.getElementById('authorBadge').textContent = t.author;
      document.getElementById('navOverview').textContent = t.navOverview;
      document.getElementById('navReturns').textContent = t.navReturns;
      document.getElementById('navAbout').textContent = t.navAbout;
      document.getElementById('footerText').innerHTML = t.footer;

      // Filter labels
      document.querySelector('label[for="fMetric"]').textContent = t.fMetric;
      const mSel = document.getElementById('fMetric');
      mSel.options[0].textContent = t.optSales;
      mSel.options[1].textContent = t.optUnits;
      document.querySelector('label[for="fCategory"]').textContent = t.fCategory;
      document.querySelector('label[for="fProduct"]').textContent = t.fProduct;
      document.querySelector('label[for="fShift"]').textContent = t.fShift;
      document.querySelector('label[for="fSection"]').textContent = t.fSection;
      document.querySelector('label[for="fFrom"]').textContent = t.fFrom;
      document.querySelector('label[for="fTo"]').textContent = t.fTo;
      document.querySelector('.reset-btn').textContent = t.reset;

      // Translate dropdown option labels while preserving values
      const updateOpts = (id, group) => {
        const sel = document.getElementById(id);
        Array.from(sel.options).forEach(opt => {
          opt.textContent = opt.value === 'ALL' ? t.all : tr(group, opt.value);
        });
      };
      updateOpts('fCategory', 'categories');
      updateOpts('fProduct', 'products');
      updateOpts('fShift', 'shifts');
      updateOpts('fSection', 'sections');

      // Legend
      document.getElementById('catLegend').innerHTML = P.categories.map(c =>
        `<span class="legend-item"><span class="swatch" style="background:${CAT_COLORS[c] || '#64748b'}"></span>${tr('categories', c)}</span>`
      ).join('');

      // Overview section titles & scrollspy
      const setTxt = (sel, txt) => { const el = document.querySelector(sel); if (el) el.textContent = txt; };
      setTxt('#pane-overview .spy-title', t.onThisPage);
      setTxt('#pane-overview a[href="#ov-kpis"]', t.ovKpis);
      setTxt('#pane-overview a[href="#ov-monthly"]', t.ovMonthly);
      setTxt('#pane-overview a[href="#ov-hour"]', t.ovHour);
      setTxt('#pane-overview a[href="#ov-shares"]', t.ovShares);
      setTxt('#pane-overview a[href="#ov-products"]', t.ovProd);
      setTxt('#pane-overview a[href="#ov-heatmap"]', t.ovHeat);

      const ovMonthlyPanels = document.querySelectorAll('#ov-monthly .panel');
      ovMonthlyPanels[0].querySelector('h2').textContent = t.ovMonthly;
      ovMonthlyPanels[0].querySelector('.sub').textContent = t.ovMonthlySub;
      ovMonthlyPanels[1].querySelector('h2').textContent = t.ovDay;
      ovMonthlyPanels[1].querySelector('.sub').textContent = t.ovDaySub;

      setTxt('#ov-hour h2', t.ovHour);
      setTxt('#ov-hour .sub', t.ovHourSub);
      const ovSharePanels = document.querySelectorAll('#ov-shares .panel');
      ovSharePanels[0].querySelector('h2').textContent = t.ovCatPie;
      ovSharePanels[0].querySelector('.sub').textContent = t.ovCatPieSub;
      ovSharePanels[1].querySelector('h2').textContent = t.ovSecPie;
      ovSharePanels[1].querySelector('.sub').textContent = t.ovSecPieSub;
      ovSharePanels[2].querySelector('h2').textContent = t.ovPayPie;
      ovSharePanels[2].querySelector('.sub').textContent = t.ovPayPieSub;
      setTxt('#ov-products h2', t.ovProd);
      setTxt('#ov-products .sub', t.ovProdSub);
      setTxt('#ov-heatmap h2', t.ovHeat);
      setTxt('#ov-heatmap .sub', t.ovHeatSub);

      // Returns section titles & scrollspy
      setTxt('#pane-returns .spy-title', t.onThisPage);
      setTxt('#pane-returns a[href="#ret-kpis"]', t.retKpis);
      setTxt('#pane-returns a[href="#ret-charts"]', t.retCharts);
      setTxt('#pane-returns a[href="#ret-table"]', t.retTable);
      const retPanels = document.querySelectorAll('#ret-charts .panel');
      retPanels[0].querySelector('h2').textContent = t.retCat;
      retPanels[0].querySelector('.sub').textContent = t.retCatSub;
      retPanels[0].querySelector('.tag').textContent = CURRENT_LANG === 'en' ? 'Value (YER)' : 'القيمة (ر.ي)';
      retPanels[1].querySelector('h2').textContent = t.retProd;
      retPanels[1].querySelector('.sub').textContent = t.retProdSub;
      retPanels[1].querySelector('.tag').textContent = CURRENT_LANG === 'en' ? 'Value (YER)' : 'القيمة (ر.ي)';
      setTxt('#ret-table h2', t.retTable);
      setTxt('#ret-table .sub', t.retTableSub);

      // About Data Analyst tab
      document.getElementById('pane-reports').innerHTML = CURRENT_LANG === 'en' ? ABOUT_EN : ABOUT_AR;
    }

    function switchTab(name) {
      CURRENT_TAB = name;
      document.querySelectorAll('.nav-pill').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
      document.getElementById('tabBtn-' + name).classList.add('active');
      document.getElementById('pane-' + name).classList.add('active');
      document.getElementById('filterBar').style.display = name === 'reports' ? 'none' : 'grid';
      refreshAll();
      initScrollspy('pane-' + name);
    }

    // Scrollspy powered by IntersectionObserver (moves aria-current="location")
    let activeSpyObserver = null;
    function initScrollspy(paneId) {
      if (activeSpyObserver) {
        activeSpyObserver.disconnect();
        activeSpyObserver = null;
      }
      const pane = document.getElementById(paneId);
      if (!pane) return;
      const links = Array.from(pane.querySelectorAll('.spy-rail a'));
      const targets = links
        .map(a => document.querySelector(a.getAttribute('href')))
        .filter(Boolean);
      if (!links.length || !targets.length) return;

      const setCurrent = id => {
        links.forEach(a => {
          if (a.getAttribute('href') === '#' + id) {
            a.setAttribute('aria-current', 'location');
          } else {
            a.removeAttribute('aria-current');
          }
        });
      };

      // Update immediately on click for instant feedback
      links.forEach(a => {
        a.onclick = () => {
          const id = a.getAttribute('href').slice(1);
          setCurrent(id);
        };
      });

      activeSpyObserver = new IntersectionObserver(entries => {
        const visible = entries
          .filter(e => e.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible.length) {
          setCurrent(visible[0].target.id);
        }
      }, {
        rootMargin: '-110px 0px -55% 0px',
        threshold: 0.05
      });

      targets.forEach(t => activeSpyObserver.observe(t));
    }

    function getFiltered() {
      const cat = document.getElementById('fCategory').value;
      const prod = document.getElementById('fProduct').value;
      const shift = document.getElementById('fShift').value;
      const sec = document.getElementById('fSection').value;
      const from = document.getElementById('fFrom').value;
      const to = document.getElementById('fTo').value;
      return P.rows.filter(r =>
        (cat === 'ALL' || r[9] === cat) &&
        (prod === 'ALL' || r[8] === prod) &&
        (shift === 'ALL' || r[5] === shift) &&
        (sec === 'ALL' || r[6] === sec) &&
        (!from || r[1] >= from) &&
        (!to || r[1] <= to)
      );
    }

    // Clean concise Arabic display labels (strips English parentheticals & shortens sections)
    function shortLabel(s) {
      if (!s) return '';
      if (s === 'الطابق العلوي (عوائل)') return 'قسم العوائل';
      if (s === 'الطابق الأرضي (أفراد)') return 'قسم الأفراد';
      if (s === 'سفري (Takeaway)') return 'سفري';
      if (s === 'حجز مسبق / مناسبات') return 'حجز مسبق';
      return s.replace(/\s*\([A-Za-z0-9\/\s&\-\.]+\)\s*$/g, '').trim();
    }

    function pctTooltip(ctx) {
      const total = ctx.dataset.data.reduce((a, b) => a + b, 0);
      const val = ctx.parsed;
      const pct = total ? (val / total * 100).toFixed(2) : '0.00';
      return ` ${ctx.label}: ${fmt(val)} (${pct}%)`;
    }

    // Custom Chart.js plugin to draw Arabic name + percentage right beside EVERY pie slice (including small ones like غير محدد)
    const outsidePieLabels = {
      id: 'outsidePieLabels',
      afterDatasetsDraw(chart) {
        const { ctx, data } = chart;
        const meta = chart.getDatasetMeta(0);
        if (!meta || !meta.data.length) return;
        const ds = data.datasets[0];
        const total = ds.data.reduce((a, b) => a + b, 0);
        if (!total) return;

        ctx.save();
        ctx.textBaseline = 'middle';

        meta.data.forEach((arc, i) => {
          const val = ds.data[i];
          if (!val) return;
          const pct = (val / total * 100);
          const angle = (arc.startAngle + arc.endAngle) / 2;
          const r = arc.outerRadius;
          const extraR = pct < 2 ? 22 : 12;
          const x = arc.x + Math.cos(angle) * (r + extraR);
          const y = arc.y + Math.sin(angle) * (r + extraR);
          const isRight = Math.cos(angle) >= 0;

          ctx.textAlign = isRight ? 'left' : 'right';
          const label = shortLabel(data.labels[i]);
          const pctText = pct.toFixed(2) + '%';

          ctx.fillStyle = '#0f172a';
          ctx.font = '700 11px "Segoe UI", Tahoma, Arial, sans-serif';
          ctx.fillText(label, x, y - 7);

          ctx.fillStyle = '#334155';
          ctx.font = '700 10.5px "Segoe UI", Tahoma, Arial, sans-serif';
          ctx.fillText(pctText, x, y + 8);
        });
        ctx.restore();
      }
    };

    function refreshAll() {
      const t = I18N[CURRENT_LANG];
      const metric = document.getElementById('fMetric').value;
      const isSales = metric === 'sales';
      const valIdx = isSales ? 11 : 10;
      const mLabel = isSales ? t.mSalesFull : t.mUnitsFull;
      const mShort = isSales ? t.mSales : t.mUnits;
      document.querySelectorAll('[data-mtag]').forEach(el => { el.textContent = mShort; });

      const filtered = getFiltered();
      const completed = filtered.filter(r => r[15] === 'مكتمل');
      const returns = filtered.filter(r => r[15] !== 'مكتمل');

      renderOverview(completed, returns, valIdx, mLabel, isSales);
      renderReturns(returns, completed);
    }

    function renderOverview(completed, returns, valIdx, mLabel, isSales) {
      const t = I18N[CURRENT_LANG];
      const totalSales = completed.reduce((s, r) => s + r[11], 0);
      const totalUnits = completed.reduce((s, r) => s + r[10], 0);
      const totalProfit = completed.reduce((s, r) => s + r[13], 0);
      const orders = new Set(completed.map(r => r[0])).size;
      const aov = orders ? Math.round(totalSales / orders) : 0;
      const itemsPerOrder = orders ? (totalUnits / orders).toFixed(2) : '0.00';
      const avgUnitPrice = totalUnits ? Math.round(totalSales / totalUnits) : 0;
      const margin = totalSales ? (totalProfit / totalSales * 100).toFixed(1) : '0.0';
      const retAbsVal = Math.abs(returns.reduce((s, r) => s + r[11], 0));
      const retUnits = Math.abs(returns.reduce((s, r) => s + r[10], 0));

      const kpis = CURRENT_LANG === 'en' ? [
        { label: 'Total Sales', val: fmt(totalSales) + ' ' + t.curr, sub: `Gross Profit: ${fmt(totalProfit)} ${t.curr} (${margin}%)` },
        { label: 'Total Orders', val: fmt(orders), sub: 'Unique completed invoices' },
        { label: 'Units Sold', val: fmt(totalUnits) + ' ' + t.unit, sub: `Returns: ${fmt(retUnits)} ${t.unit} (${fmt(retAbsVal)} ${t.curr})` },
        { label: 'Avg. Order Value (AOV)', val: fmt(aov) + ' ' + t.curr, sub: 'Average spend per invoice' },
        { label: 'Items per Order', val: itemsPerOrder, sub: 'Average units per invoice' },
        { label: 'Avg. Unit Price', val: fmt(avgUnitPrice) + ' ' + t.curr, sub: 'Average price per unit sold' },
      ] : [
        { label: 'إجمالي المبيعات', val: fmt(totalSales) + ' ر.ي', sub: `إجمالي الربح: ${fmt(totalProfit)} ر.ي (${margin}%)` },
        { label: 'إجمالي الطلبات', val: fmt(orders), sub: `فواتير فريدة مكتملة` },
        { label: 'الكميات المباعة', val: fmt(totalUnits) + ' وحدة', sub: `مرتجعات: ${fmt(retUnits)} وحدة (${fmt(retAbsVal)} ر.ي)` },
        { label: 'متوسط قيمة الطلب (AOV)', val: fmt(aov) + ' ر.ي', sub: `متوسط إنفاق العميل في الفاتورة` },
        { label: 'متوسط القطع في الطلب', val: itemsPerOrder, sub: `متوسط عدد الأصناف في الفاتورة` },
        { label: 'متوسط سعر الوحدة', val: fmt(avgUnitPrice) + ' ر.ي', sub: `متوسط سعر القطعة المباعة` },
      ];
      document.getElementById('overviewKpis').innerHTML = kpis.map(k =>
        `<div class="kpi-card"><div class="kpi-label">${k.label}</div><div class="kpi-val">${k.val}</div><div class="kpi-sub">${k.sub}</div></div>`
      ).join('');

      // Group helper
      const sumBy = (rows, keyIdx, vIdx) => {
        const m = {};
        rows.forEach(r => { m[r[keyIdx]] = (m[r[keyIdx]] || 0) + r[vIdx]; });
        return m;
      };

      // 1. Monthly
      const mMap = sumBy(completed, 2, valIdx);
      const mKeys = Object.keys(mMap).sort();
      destroyChart('monthly');
      charts.monthly = new Chart(document.getElementById('monthlyChart'), {
        type: 'line',
        data: {
          labels: mKeys,
          datasets: [{
            label: mLabel, data: mKeys.map(k => mMap[k]),
            borderColor: '#2563eb', backgroundColor: 'rgba(37,99,235,0.10)',
            fill: true, tension: 0.3, borderWidth: 3, pointRadius: 5, pointBackgroundColor: '#1e3a8a'
          }]
        },
        options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => ` ${fmt(c.parsed.y)}` } } }, scales: { y: { beginAtZero: true } } }
      });

      // 2. Day of week
      const dMap = sumBy(completed, 4, valIdx);
      destroyChart('day');
      charts.day = new Chart(document.getElementById('dayChart'), {
        type: 'bar',
        data: {
          labels: P.day_order.map(d => tr('days', d)),
          datasets: [{ label: mLabel, data: P.day_order.map(d => dMap[d] || 0), backgroundColor: '#4e79a7', borderRadius: 6 }]
        },
        options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => ` ${fmt(c.parsed.y)}` } } }, scales: { y: { beginAtZero: true } } }
      });

      // 3. Hour of day + Shift tooltip
      const hMap = {};
      const hShift = {};
      completed.forEach(r => {
        const h = r[3];
        hMap[h] = (hMap[h] || 0) + r[valIdx];
        if (!hShift[h]) hShift[h] = {};
        hShift[h][r[5]] = (hShift[h][r[5]] || 0) + 1;
      });
      const hKeys = Object.keys(hMap).map(Number).sort((a, b) => a - b);
      const topShift = h => {
        const s = hShift[h] || {};
        return Object.entries(s).sort((a, b) => b[1] - a[1])[0]?.[0] || 'غير محدد';
      };
      destroyChart('hour');
      charts.hour = new Chart(document.getElementById('hourChart'), {
        type: 'line',
        data: {
          labels: hKeys.map(h => h + ':00'),
          datasets: [{
            label: mLabel, data: hKeys.map(h => hMap[h]),
            borderColor: '#0284c7', backgroundColor: 'rgba(2,132,199,0.09)',
            fill: true, tension: 0.3, borderWidth: 3, pointRadius: 4,
            pointBackgroundColor: hKeys.map(h => topShift(h) === 'صباحي' ? '#f28e2b' : '#1e3a8a')
          }]
        },
        options: {
          responsive: true, maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: { callbacks: { label: c => ` ${mLabel}: ${fmt(c.parsed.y)}`, afterLabel: c => ` ${CURRENT_LANG === 'en' ? 'Shift' : 'الوردية'}: ${tr('shifts', topShift(hKeys[c.dataIndex]))}` } }
          },
          scales: { y: { beginAtZero: true } }
        }
      });

      // 4. Category Pie (DISTINCT colors + direct outside labels)
      const cMap = sumBy(completed, 9, valIdx);
      const cEntries = Object.entries(cMap).sort((a, b) => b[1] - a[1]);
      destroyChart('catPie');
      charts.catPie = new Chart(document.getElementById('catPie'), {
        type: 'pie',
        plugins: [outsidePieLabels],
        data: {
          labels: cEntries.map(e => tr('categories', e[0])),
          datasets: [{ data: cEntries.map(e => e[1]), backgroundColor: cEntries.map(e => CAT_COLORS[e[0]] || '#64748b'), borderWidth: 2, borderColor: '#fff' }]
        },
        options: {
          responsive: true, maintainAspectRatio: false,
          layout: { padding: { top: 28, bottom: 28, left: 82, right: 82 } },
          plugins: { legend: { display: false }, tooltip: { callbacks: { label: pctTooltip } } }
        }
      });

      // 5. Section Pie (reactive to metric switcher + distinct colors + direct outside labels)
      const sMap = sumBy(completed, 6, valIdx);
      const sEntries = Object.entries(sMap).sort((a, b) => b[1] - a[1]);
      destroyChart('secPie');
      charts.secPie = new Chart(document.getElementById('secPie'), {
        type: 'pie',
        plugins: [outsidePieLabels],
        data: {
          labels: sEntries.map(e => tr('sections', e[0])),
          datasets: [{ data: sEntries.map(e => e[1]), backgroundColor: SEC_COLORS, borderWidth: 2, borderColor: '#fff' }]
        },
        options: {
          responsive: true, maintainAspectRatio: false,
          layout: { padding: { top: 30, bottom: 30, left: 96, right: 96 } },
          plugins: { legend: { display: false }, tooltip: { callbacks: { label: pctTooltip } } }
        }
      });

      // 6. Payment Pie (reactive to metric switcher + distinct colors + direct outside labels)
      const pMap = sumBy(completed, 14, valIdx);
      const pEntries = Object.entries(pMap).sort((a, b) => b[1] - a[1]);
      destroyChart('payPie');
      charts.payPie = new Chart(document.getElementById('payPie'), {
        type: 'pie',
        plugins: [outsidePieLabels],
        data: {
          labels: pEntries.map(e => tr('payments', e[0])),
          datasets: [{ data: pEntries.map(e => e[1]), backgroundColor: PAY_COLORS, borderWidth: 2, borderColor: '#fff' }]
        },
        options: {
          responsive: true, maintainAspectRatio: false,
          layout: { padding: { top: 30, bottom: 30, left: 78, right: 78 } },
          plugins: { legend: { display: false }, tooltip: { callbacks: { label: pctTooltip } } }
        }
      });

      // 7. Products Bar Chart (colored by Category + dual-metric tooltip: Sales AND Units)
      const prodVal = {};
      const prodSales = {};
      const prodUnits = {};
      const prodCat = {};
      completed.forEach(r => {
        prodVal[r[8]] = (prodVal[r[8]] || 0) + r[valIdx];
        prodSales[r[8]] = (prodSales[r[8]] || 0) + r[11];
        prodUnits[r[8]] = (prodUnits[r[8]] || 0) + r[10];
        prodCat[r[8]] = r[9];
      });
      const prodEntries = Object.entries(prodVal).sort((a, b) => b[1] - a[1]).slice(0, 12);
      destroyChart('prod');
      charts.prod = new Chart(document.getElementById('prodChart'), {
        type: 'bar',
        data: {
          labels: prodEntries.map(e => CURRENT_LANG === 'en' ? tr('products', e[0]) : shortLabel(e[0])),
          datasets: [{ label: mLabel, data: prodEntries.map(e => e[1]), backgroundColor: prodEntries.map(e => CAT_COLORS[prodCat[e[0]]] || '#4e79a7'), borderRadius: 6 }]
        },
        options: {
          indexAxis: 'y', responsive: true, maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                title: items => tr('products', prodEntries[items[0].dataIndex][0]),
                label: c => {
                  const key = prodEntries[c.dataIndex][0];
                  return CURRENT_LANG === 'en' ? [
                    ` Sales: ${fmt(prodSales[key])} YER`,
                    ` Units: ${fmt(prodUnits[key])} units`,
                    ` Category: ${tr('categories', prodCat[key])}`
                  ] : [
                    ` المبيعات: ${fmt(prodSales[key])} ر.ي`,
                    ` الكميات: ${fmt(prodUnits[key])} وحدة`,
                    ` التصنيف: ${prodCat[key]}`
                  ];
                }
              }
            }
          },
          scales: {
            x: {
              beginAtZero: true,
              ticks: {
                maxTicksLimit: 5,
                autoSkip: true,
                callback: compactTick
              }
            }
          }
        }
      });

      // 8. Heatmap (Top 10 products x Arabic weekdays)
      const top10 = prodEntries.slice(0, 10).map(e => e[0]);
      const mat = {};
      top10.forEach(p => { mat[p] = {}; P.day_order.forEach(d => { mat[p][d] = 0; }); });
      completed.forEach(r => { if (mat[r[8]]) mat[r[8]][r[4]] += r[valIdx]; });
      let maxV = 0;
      top10.forEach(p => P.day_order.forEach(d => { if (mat[p][d] > maxV) maxV = mat[p][d]; }));
      let h = `<thead><tr><th class="r">${CURRENT_LANG === 'en' ? 'Product' : 'اسم الصنف'}</th>` + P.day_order.map(d => `<th>${tr('days', d)}</th>`).join('') + '</tr></thead><tbody>';
      top10.forEach(p => {
        h += `<tr><td class="prod-name">${tr('products', p)}</td>`;
        P.day_order.forEach(d => {
          const v = mat[p][d];
          const ratio = maxV ? v / maxV : 0;
          const alpha = (0.05 + ratio * 0.78).toFixed(2);
          const tc = ratio > 0.55 ? '#ffffff' : '#0f172a';
          h += `<td style="background:rgba(37,99,235,${alpha});color:${tc};direction:ltr;">${fmt(v)}</td>`;
        });
        h += '</tr>';
      });
      h += '</tbody>';
      document.getElementById('heatmapTbl').innerHTML = h;
    }

    function renderReturns(returns, completed) {
      const tLang = I18N[CURRENT_LANG];
      const retVal = Math.abs(returns.reduce((s, r) => s + r[11], 0));
      const retUnits = Math.abs(returns.reduce((s, r) => s + r[10], 0));
      const retOrders = new Set(returns.map(r => r[0])).size;
      const compSales = completed.reduce((s, r) => s + r[11], 0);
      const retRate = compSales ? (retVal / compSales * 100).toFixed(2) : '0.00';

      document.getElementById('returnsKpis').innerHTML = (CURRENT_LANG === 'en' ? [
        { label: 'Returns & Cancellations Value', val: fmt(retVal) + ' ' + tLang.curr, sub: 'Total refunded / cancelled amount' },
        { label: 'Returned Units', val: fmt(retUnits) + ' ' + tLang.unit, sub: 'Total pieces returned' },
        { label: 'Returned Invoices', val: fmt(retOrders), sub: 'Unique invoices with returns' },
        { label: 'Return Rate', val: retRate + '%', sub: 'Share of completed sales' },
      ] : [
        { label: 'قيمة المرتجعات والملغيات', val: fmt(retVal) + ' ر.ي', sub: 'إجمالي المبالغ المستردة/الملغاة' },
        { label: 'عدد الوحدات المرتجعة', val: fmt(retUnits) + ' وحدة', sub: 'عدد القطع التي تم إرجاعها' },
        { label: 'عدد الفواتير المرتجعة', val: fmt(retOrders), sub: 'فواتير فريدة تحتوي على إرجاع' },
        { label: 'نسبة المرتجعات من المبيعات', val: retRate + '%', sub: 'مقارنة بإجمالي المبيعات المكتملة' },
      ]).map(k => `<div class="kpi-card danger"><div class="kpi-label">${k.label}</div><div class="kpi-val">${k.val}</div><div class="kpi-sub">${k.sub}</div></div>`).join('');

      document.getElementById('retCountTag').textContent = `${fmt(returns.length)} ${tLang.retOps}`;

      // Returns by category
      const rcMap = {};
      returns.forEach(r => { rcMap[r[9]] = (rcMap[r[9]] || 0) + Math.abs(r[11]); });
      const rcEntries = Object.entries(rcMap).sort((a, b) => b[1] - a[1]);
      destroyChart('retCat');
      charts.retCat = new Chart(document.getElementById('retCatChart'), {
        type: 'bar',
        data: { labels: rcEntries.map(e => tr('categories', e[0])), datasets: [{ label: tLang.curr, data: rcEntries.map(e => e[1]), backgroundColor: rcEntries.map(e => CAT_COLORS[e[0]] || '#e15759'), borderRadius: 6 }] },
        options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => ` ${fmt(c.parsed.y)} ${tLang.curr}` } } }, scales: { y: { beginAtZero: true } } }
      });

      // Returns by product (horizontal bar chart matching Overview prodChart with dual-metric tooltip)
      const rpMap = {};
      const rpUnits = {};
      const rpCat = {};
      returns.forEach(r => {
        rpMap[r[8]] = (rpMap[r[8]] || 0) + Math.abs(r[11]);
        rpUnits[r[8]] = (rpUnits[r[8]] || 0) + Math.abs(r[10]);
        rpCat[r[8]] = r[9];
      });
      const rpEntries = Object.entries(rpMap).sort((a, b) => b[1] - a[1]);
      destroyChart('retProd');
      charts.retProd = new Chart(document.getElementById('retProdChart'), {
        type: 'bar',
        data: {
          labels: rpEntries.map(e => CURRENT_LANG === 'en' ? tr('products', e[0]) : shortLabel(e[0])),
          datasets: [{ label: tLang.curr, data: rpEntries.map(e => e[1]), backgroundColor: rpEntries.map(e => CAT_COLORS[rpCat[e[0]]] || '#e15759'), borderRadius: 6 }]
        },
        options: {
          indexAxis: 'y',
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                title: items => tr('products', rpEntries[items[0].dataIndex][0]),
                label: c => {
                  const key = rpEntries[c.dataIndex][0];
                  return CURRENT_LANG === 'en' ? [
                    ` Value: ${fmt(rpMap[key])} YER`,
                    ` Units: ${fmt(rpUnits[key])} units`,
                    ` Category: ${tr('categories', rpCat[key])}`
                  ] : [
                    ` القيمة: ${fmt(rpMap[key])} ر.ي`,
                    ` الكميات: ${fmt(rpUnits[key])} وحدة`,
                    ` التصنيف: ${rpCat[key]}`
                  ];
                }
              }
            }
          },
          scales: {
            x: {
              beginAtZero: true,
              ticks: {
                maxTicksLimit: 5,
                autoSkip: true,
                callback: compactTick
              }
            }
          }
        }
      });

      // Table (without Cashier column)
      const ths = tLang.tblHeaders;
      let t = `<thead><tr><th>${ths[0]}</th><th>${ths[1]}</th><th>${ths[2]}</th><th class="r">${ths[3]}</th><th>${ths[4]}</th><th>${ths[5]}</th><th>${ths[6]}</th><th>${ths[7]}</th></tr></thead><tbody>`;
      if (!returns.length) {
        t += `<tr><td colspan="8" style="padding:18px;color:#64748b;">${tLang.retEmpty}</td></tr>`;
      } else {
        returns.forEach(r => {
          t += `<tr><td>${r[0]}</td><td>${r[1]}</td><td>${tr('shifts', r[5])}</td><td class="r">${tr('products', r[8])}</td><td>${tr('categories', r[9])}</td><td>${Math.abs(r[10])}</td><td style="color:#b91c1c;font-weight:700;">${fmt(Math.abs(r[11]))}</td><td>${tr('status', r[15])}</td></tr>`;
        });
      }
      t += '</tbody>';
      document.getElementById('returnsTbl').innerHTML = t;
    }

    applyStaticLanguage();
    refreshAll();
    initScrollspy('pane-overview');
  </script>
</body>
</html>
""".replace("__PAYLOAD__", json.dumps(payload, ensure_ascii=False))

OUT_HTML.write_text(html, encoding="utf-8")
print("Wrote upgraded interactive index.html bytes:", OUT_HTML.stat().st_size)
