# QuickCart Marketplace Supply-Demand Optimization

Portfolio-grade marketplace analytics capstone answering: **Where is QuickCart supply-constrained, and which intervention has the best ROI?**

> Status: reproducible synthetic-data project. Run the pipeline to populate the evidence-backed findings below.
> ## Live application

## Live application

**Streamlit dashboard:** https://quickcart-marketplace-optimization.streamlit.app

**GitHub repository:** https://github.com/Aakanshak/quickcart-marketplace-optimization

## Executive snapshot

- **Problem:** unfulfilled demand creates lost gross bookings and weak customer experience.
- **My role:** framed the business case, designed the synthetic marketplace, built SQL/Python analytics, evaluated an incentive experiment, modeled elasticity, created a pricing policy, and shipped an interactive Streamlit decision tool.
- **Tools:** Python, pandas, NumPy, Faker, SciPy, statsmodels, scikit-learn, SQLite, SQL, Plotly, Streamlit, Excel.
- **Decision:** use targeted incentives in statistically validated zone-hours, bounded surge for acute shortfalls, and expansion only for persistent structural gaps.

## Key findings

- Rush-hour demand is **1.60×** overnight off-peak demand; Zones 03, 07, 14, and 18 are the four largest persistent average-gap zones.
- Randomized incentives increased fulfillment from **58.77% to 65.24%**: **+6.47 percentage points** (zone-cluster bootstrap 95% CI **+5.07 to +7.51 points**, Welch **p < 0.001**).
- The powered test implied approximately **3,184 incremental orders** at **$5.10 per incremental order**, recovering an illustrative **$79.6K in gross bookings**.
- Observed surge is negatively associated with fulfillment after controls because it is triggered by severe pressure; the project labels this endogeneity explicitly and recommends a randomized pricing pilot.

## Architecture

```mermaid
flowchart LR
  A[Business framing] --> B[Synthetic event generator]
  B --> C[(SQLite + cached CSVs)]
  C --> D[SQL gap analysis]
  C --> E[Python ETL]
  E --> F[Elasticity model]
  E --> G[Incentive A/B test]
  F --> H[Pricing engine]
  G --> H
  H --> I[Streamlit dashboard]
  G --> J[Executive memo + RICE]
```

## Repository map

| Folder | Deliverable |
|---|---|
| `01-business-case` | Discovery document and intervention business case |
| `02-data` | Reproducible synthetic data, DDL, SQLite loader |
| `03-etl-and-analysis` | SQL, ETL, analysis marts, EDA notebook |
| `04-experiment` | Elasticity model, powered A/B analysis, findings |
| `05-product-strategy` | Metrics, pricing engine, RICE workbook |
| `06-dashboard` | Streamlit dashboard with heatmap and simulator |
| `07-executive-memo` | VP-ready recommendation memo |

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r 06-dashboard/requirements.txt
python run_pipeline.py
streamlit run 06-dashboard/app.py
```

The dashboard reads committed/cached CSV outputs and does not require a cloud database. For Streamlit Community Cloud, set the main file to `06-dashboard/app.py`.

## Analytical standards

- Seeded generation for reproducibility.
- Explicit data-generating process and constrained-zone ground truth.
- Welch t-test plus zone-cluster bootstrap confidence intervals.
- Pre-analysis power calculation and minimum detectable effect.
- Elasticity regression with time and zone controls; observational estimates are not labeled causal.
- Decision guardrails on customer price, incentive cost, and projected demand loss.

## Resume-ready impact bullets

- Built an end-to-end marketplace decision system across 20 zones and 43,200 zone-hours, integrating SQL, Python, experimentation, optimization, Excel, and Streamlit.
- Quantified supply-demand shortfalls and translated statistically measured treatment lift into incremental orders, cost per incremental order, and revenue recovery.
- Developed an interactive zone-hour surge simulator and constrained recommendation policy to support Ops, Product, and Finance tradeoffs.

All figures above are generated from seed 42 and stored in `04-experiment/incentive_results.json`; rerun `python run_pipeline.py` to reproduce them.

## Limitations

This is a synthetic capstone, not a production causal pricing system. A real deployment would require GPS/traffic signals, driver online/acceptance behavior, customer-level repeated measures, randomized price tests, interference-aware experimentation, and monitoring for fairness and marketplace spillovers.

### So what?

The repository demonstrates not only analysis, but a traceable path from an ambiguous executive question to an operational decision product.
