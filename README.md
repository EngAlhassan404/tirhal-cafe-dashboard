# Tirhal Cafe — Interactive Sales & Returns Analytics Dashboard

[![Live Demo](https://img.shields.io/badge/Live%20Dashboard-Spacefast-2563EB?style=for-the-badge)](https://tirhal-cafe-dashboard.space.fast/)
[![Python](https://img.shields.io/badge/Python-pandas-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Chart.js](https://img.shields.io/badge/Frontend-Chart.js-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)](https://www.chartjs.org/)
[![Bilingual](https://img.shields.io/badge/Language-EN%20%7C%20AR-0EA5E9?style=for-the-badge)](https://tirhal-cafe-dashboard.space.fast/)

An end-to-end **data cleaning, analysis, and bilingual interactive web dashboard** built for **Tirhal Cafe** (synthetic local-market POS portfolio dataset, H1 2025, YER).

### Live Dashboard
**[https://tirhal-cafe-dashboard.space.fast/](https://tirhal-cafe-dashboard.space.fast/)**

---

## Project Overview

This project transforms raw, inconsistent POS transaction logs into a validated analytical dataset and a responsive, self-contained interactive dashboard designed for business owners and decision-makers.

### Key Highlights
- **End-to-End Python Pipeline:** Automated ingestion, text standardization, calculation reconciliation, duplicate removal, and structured JSON export.
- **Bilingual Single-Page Web Dashboard (`EN | عربي`):** Starts in English (`LTR`) with full `LTR ↔ RTL` layout flipping and persistent language preference (`localStorage`).
- **Interactive Client-Side Filtering:** Filter dynamically by metric, category, product, shift, section, and date range with instant chart and KPI updates.
- **Dedicated Returns & Cancellations View:** Separates completed revenue from cancelled/returned orders for transparent operational tracking.
- **Alternative Streamlit App Included:** Lightweight prototype dashboard in `04_Streamlit_App/`.

---

## Data Cleaning & Reconciliation Summary

| Metric | Value |
| :--- | ---: |
| Raw rows ingested | `5,000` |
| Exact duplicate rows removed | `261` |
| Clean rows retained | `4,739` |
| Completed order lines | `4,719` |
| Cancelled / returned order lines | `20` |
| Calculation mismatches fixed (`Total = Qty × Unit Price`) | `15` |
| Payment method values standardized | `4,937` |
| Product names standardized | `347` |
| Missing shifts imputed | `16` |
| Missing sections filled | `10` |
| Missing cashiers filled | `9` |

---

## Headline Business KPIs (H1 2025)

| KPI | Value |
| :--- | ---: |
| Gross Revenue | `21,702,800 YER` |
| Returns & Cancellations | `-95,300 YER` |
| Net Revenue | `21,607,500 YER` |
| Gross Profit (estimated) | `12,377,020 YER` (`57.0%` margin) |
| Total Unique Orders | `2,298` |
| Total Units Sold | `5,974` |
| Average Order Value (AOV) | `9,444 YER` |
| Average Items per Order | `2.60` |
| Average Unit Price | `3,633 YER` |

---

## Repository Structure

```text
tirhal-cafe-dashboard/
├── 01_Raw_Data/
│   ├── README.md
│   └── tirhal_cafe_sales_raw.csv
├── 02_Cleaned_Data/
│   ├── cleaning_log.md
│   ├── cleaning_summary.json
│   └── tirhal_cafe_sales_clean.csv
├── 03_Analysis_Scripts/
│   ├── analyze_tirhal_cafe.py      # Python/pandas cleaning & KPI pipeline
│   └── build_web_dashboard.py      # Interactive Chart.js HTML generator
├── 04_Streamlit_App/
│   ├── app.py
│   └── requirements.txt
├── 05_Report_and_Narrative/
│   └── executive_report_ar.md
├── 06_Web_Dashboard/
│   ├── dashboard_data.json
│   ├── hero_coffee.jpg
│   └── index.html                  # Deployed static web dashboard
└── README.md
```

---

## How to Run Locally

### 1. Run the Cleaning & Analysis Pipeline
```bash
python 03_Analysis_Scripts/analyze_tirhal_cafe.py
```

### 2. Rebuild the Interactive Web Dashboard
```bash
python 03_Analysis_Scripts/build_web_dashboard.py
```
Then open `06_Web_Dashboard/index.html` in any modern browser.

### 3. Optional: Run the Streamlit Prototype
```bash
pip install -r 04_Streamlit_App/requirements.txt
streamlit run 04_Streamlit_App/app.py
```

---

## Notes
- The dataset is a **synthetic local-market demo** created for portfolio and analytical demonstration purposes.
- Built by **Alhassan Ali Mubarak Bahbah** (`EngAlhassan404`).
