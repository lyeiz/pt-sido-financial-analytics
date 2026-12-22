# Financial Performance Analytics — PT Sido Muncul Tbk (IDX: SIDO)

[![Python](https://img.shields.io/badge/Python-3.10%2B-0E5A4B?style=flat-square)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?style=flat-square)](https://pandas.pydata.org/)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Visualization-3F4F75?style=flat-square)](https://plotly.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Web%20Dashboard-FF4B4B?style=flat-square)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-C4A052?style=flat-square)](LICENSE)

End-to-end financial data analytics project evaluating the quarterly and annual performance of **PT Industri Jamu dan Farmasi Sido Muncul Tbk (`IDX: SIDO`)** across **12 quarters (2023 Q1 – 2025 Q4)**. This repository includes accounting validation pipelines, financial ratio modeling, a reproducible Jupyter Notebook, an automated CLI reporting script, and an interactive Streamlit dashboard supporting custom CSV ingestion.

---

## Dashboard Overview

![Dashboard Ringkasan Kinerja Keuangan SIDO 2023-2025](output_charts/04_dashboard_ringkasan.png)

<details>
<summary>Additional Charts (Quarterly Trends & YoY Growth)</summary>

### Quarterly Trends — Net Sales, Net Income, and Operating Cash Flow
![Tren Kuartalan SIDO](output_charts/01_tren_kuartalan.png)

### Annual YoY Growth — Net Sales vs. Net Income
![Pertumbuhan Tahunan SIDO](output_charts/03_pertumbuhan_yoy.png)

</details>

---

## Business Objectives

This analysis addresses five core financial performance questions based on official interim and audited annual financial statements:

1. **Revenue Trajectory:** How did net sales evolve from 2023 to 2025?
2. **Earnings Consistency:** Did net income grow consistently across periods?
3. **Profitability & Returns:** How effectively did the company convert revenue, assets, and equity into profit (`GPM`, `OPM`, `NPM`, `ROA`, `ROE`)?
4. **Solvency Structure:** How conservative or leveraged is the funding structure (`DAR`, `DER`)?
5. **Cash Flow Quality:** Does Operating Cash Flow (`OCF`) consistently back net earnings?

---

## Key Financial Summary (2023–2025)

*All monetary values are in **IDR million** unless stated otherwise.*

| Metric | FY 2023 | FY 2024 | FY 2025 | 2023–2025 Change / Note |
| :--- | ---: | ---: | ---: | :--- |
| **Net Sales** | 3,565,930 | 3,919,084 | 4,079,659 | +14.41% cumulative (avg. Rp3.85T/yr) |
| **Net Income** | 950,648 | 1,171,026 | 1,229,202 | +29.30% cumulative |
| **Operating Cash Flow (OCF)** | 1,055,394 | 1,150,929 | 1,253,401 | +18.76% cumulative |
| **Net Profit Margin (NPM)** | 26.66% | 29.88% | 30.13% | +3.47 percentage points |
| **Debt to Asset Ratio (DAR, Q4)** | 12.97% | 11.47% | 15.25% | Low liability proportion |
| **Debt to Equity Ratio (DER, Q4)** | 14.91% | 12.95% | 17.99% | Conservative capital structure |
| **Net Sales Growth (YoY)** | — | +9.90% | +4.10% | Positive growth, decelerating in 2025 |
| **Net Income Growth (YoY)** | — | +23.18% | +4.97% | Positive growth, decelerating in 2025 |

### Key Takeaways
- **Sustained Growth with 2025 Deceleration:** Net sales expanded from **Rp3.57T (2023)** to **Rp4.08T (2025)**, though YoY revenue growth moderated from `9.90%` in 2024 to `4.10%` in 2025.
- **Expanding Profitability:** Annual `NPM` improved steadily from `26.66%` to `30.13%`. Quarterly ranges across 2023–2025: `GPM` `52.27%–62.95%`, `OPM` `24.38%–46.65%`, `NPM` `19.57%–37.07%`, `ROA` `3.78%–11.06%`, and `ROE` `4.15%–12.57%`.
- **Strong Cash Generation:** Operating Cash Flow grew every year (`Rp1.06T -> Rp1.15T -> Rp1.25T`) and exceeded net income in both 2023 and 2025.
- **Verified Data Integrity:** 12 quarterly records, `0` missing values, `0` duplicate rows, `0` gross profit reconciliation variance, and `0` balance sheet equation variance (`Assets = Liabilities + Equity`).

---

## Methodology & Formulas

- **Quarterly Standalone Transformation:**
  - *Flow data* (Net Sales, COGS, Profit, OCF) are converted from cumulative interim reports to standalone quarterly figures (`Q2 = 6M - 3M`, `Q3 = 9M - 6M`, `Q4 = FY - 9M`).
  - *Stock data* (Total Assets, Total Liabilities, Total Equity) use quarter-end balances.
- **Financial Ratios:**
  - `GPM` = `(Gross Profit / Net Sales) * 100%`
  - `OPM` = `(Operating Profit / Net Sales) * 100%`
  - `NPM` = `(Net Income / Net Sales) * 100%`
  - `ROA` = `(Net Income / Average Assets) * 100%` *(quarterly, non-annualized; 2023 Q1 is `NaN` as 2022 ending balance is outside scope)*
  - `ROE` = `(Net Income / Average Equity) * 100%` *(quarterly, non-annualized)*
  - `DAR` = `(Total Liabilities / Total Assets) * 100%`
  - `DER` = `(Total Liabilities / Total Equity) * 100%`

---

## Features

1. **Interactive Web Dashboard (`dashboard_sido.py`)**
   - Built with Streamlit and Plotly, featuring KPI summary cards, year filtering, interactive trend charts, and accounting validation indicators.
   - Supports **custom CSV upload** in two modes: replace the full dataset (for another company or period) or append new quarters to the existing SIDO dataset.
   - Flexible CSV ingestion with automatic delimiter detection (`,` or `;`), Indonesian/English column alias mapping, currency format normalization, partial-year (YTD) handling, and CSV export of computed ratios.
2. **Reproducible Analysis Notebook (`Analisis_Keuangan_SIDO_2023_2025.ipynb`)**
   - Structured end-to-end workflow covering Discovery, Data Preparation & Accounting Validation, Model Planning, Financial Ratio Modeling, Visualizations, and Key Conclusions. Compatible with local Jupyter environments and Google Colab.
3. **Automated CLI Reporting (`analisis_sido.py`)**
   - Runs validation checks, prints ratio ranges and annual summaries to stdout, and exports publication-ready charts to `output_charts/`.

---

## Project Structure

```text
.
├── Analisis_Keuangan_SIDO_2023_2025.ipynb   # End-to-end Jupyter analysis notebook
├── dashboard_sido.py                        # Interactive Streamlit + Plotly web dashboard
├── analisis_sido.py                         # Standalone CLI analysis & chart generator
├── SIDO_data_keuangan_2023-2025_Q1-Q4.csv   # Official SIDO quarterly financial dataset (12 quarters)
├── contoh_tambah_kuartal_2026Q1.csv         # Simulated quarter file for testing CSV append mode
├── output_charts/                           # Exported high-resolution matplotlib charts (PNG)
├── .streamlit/config.toml                   # Streamlit theme configuration
├── requirements.txt                         # Python dependencies
└── LICENSE                                  # MIT License
```

---

## Getting Started

### 1. Clone Repository & Install Dependencies
```bash
git clone https://github.com/lyeiz/pt-sido-financial-analytics.git
cd pt-sido-financial-analytics
pip install -r requirements.txt
```

### 2. Run the Interactive Dashboard
```bash
streamlit run dashboard_sido.py
```

### 3. Run the CLI Analysis Script
```bash
python analisis_sido.py
```

### 4. Open the Jupyter Notebook
Open `Analisis_Keuangan_SIDO_2023_2025.ipynb` in VS Code or JupyterLab and run all cells.

---

## Data Source & Disclaimer

- **Source:** Official interim and audited annual financial statements of PT Industri Jamu dan Farmasi Sido Muncul Tbk — [SIDO Investor Relations](https://investor.sidomuncul.co.id/id/financials.html).
- **Disclaimer:** This project is strictly a historical descriptive analytics portfolio piece and does not constitute investment advice or forward-looking financial forecasts.

---

## Authors

- **Bayu Samudra B** ([@lyeiz](https://github.com/lyeiz)) — Universitas Mercu Buana
- **Arjuna Putra Raspati Pinayungan** — Universitas Mercu Buana
