# Pharma Batch Quality & Deviation Analysis

End-to-end data analytics project simulating a pharmaceutical QA/QC workflow — from synthetic data generation in Python through MySQL analysis to a Power BI dashboard.

![Project Roadmap](pharma_project_roadmap.svg)

---

## Tech Stack

| Layer | Tool |
|-------|------|
| Data generation | Python 3, pandas, numpy |
| Database | MySQL 8 |
| Visualisation | Power BI Desktop |
| Version control | Git / GitHub |

---

## Project Structure

```
pharma-qa-project/
├── phase1_python/
│   └── generate_data.py       # Synthetic dataset generator
├── phase2_sql/
│   ├── schema.sql             # DDL — CREATE DATABASE / TABLE
│   ├── load_data.py           # CSV → MySQL loader
│   └── queries.sql            # 10 analytical queries
├── phase3_powerbi/
│   ├── dax_measures.dax       # All DAX measures (25 measures, 3 pages)
│   ├── powerbi_theme.json     # Custom colour theme
│   └── dashboard_setup.md    # Step-by-step Power BI build guide
├── data/
│   ├── batches.csv            # 300 batch records (2023–2024)
│   ├── quality_tests.csv      # 1,690 lab test results
│   └── deviations.csv         # 108 deviation / CAPA records
└── pharma_project_roadmap.svg
```

---

## Dataset Overview

Three relational tables generated with realistic pharmaceutical domain logic:

### `batches` — 300 rows
One row per manufactured batch across 6 products and 3 sites.

| Column | Description |
|--------|-------------|
| `batch_id` | Unique batch identifier (BCH0001 – BCH0300) |
| `product_code` | TAB-001, TAB-002, CAP-001, CAP-002, SYR-001, INJ-001 |
| `dosage_form` | Tablet / Capsule / Syrup / Injection |
| `manufacturing_site` | Site-A Mumbai, Site-B Pune, Site-C Hyderabad |
| `yield_pct` | Actual yield as % of theoretical batch size |
| `batch_status` | Approved / Rejected / Under Review |

### `quality_tests` — 1,690 rows
5–7 tests per batch (assay, dissolution, pH, etc.) with spec limits and Pass/OOS results.

### `deviations` — 108 rows
Deviation events linked to batches, with severity (Critical / Major / Minor) and CAPA tracking (Open / In Progress / Closed).

---

## Key Insights

| Metric | Value |
|--------|-------|
| Overall batch approval rate | 97.7% |
| OOS test rate | 2.8% (47 / 1,690 tests) |
| Highest OOS test | Endotoxin — 6.4% OOS rate |
| Most deviation-prone type | Process Deviation (23 events) |
| Avg CAPA closure time — Critical | 27.5 days |
| Avg CAPA closure time — Minor | 12.7 days |
| Open / In-Progress CAPAs | 62 pending |

---

## Setup & Run

### Phase 1 — Generate the data

```bash
pip install pandas numpy
python phase1_python/generate_data.py
# Creates data/batches.csv, data/quality_tests.csv, data/deviations.csv
```

### Phase 2 — Load into MySQL

1. Start MySQL and create the database:
   ```sql
   -- In MySQL Workbench or mysql CLI:
   SOURCE phase2_sql/schema.sql;
   ```

2. Edit the credentials at the top of `load_data.py`:
   ```python
   DB_CONFIG = {
       "host":     "localhost",
       "user":     "root",
       "password": "your_password",
       "database": "pharma_qa",
   }
   ```

3. Run the loader:
   ```bash
   pip install mysql-connector-python
   python phase2_sql/load_data.py
   ```

4. Open `phase2_sql/queries.sql` in MySQL Workbench to run the 10 analytical queries.

### Phase 3 — Power BI Dashboard

Follow the step-by-step guide in [`phase3_powerbi/dashboard_setup.md`](phase3_powerbi/dashboard_setup.md):

1. Connect Power BI Desktop to the `pharma_qa` MySQL database
2. Apply `powerbi_theme.json` (View → Themes → Browse)
3. Create measures from `dax_measures.dax`
4. Build 3 report pages:
   - **Page 1 — KPI Overview**: batch approval rate, yield, OOS rate, open CAPAs
   - **Page 2 — Trend Analysis**: monthly yield & OOS trends, approval rate over time
   - **Page 3 — Deviation & CAPA**: severity split, deviation types, CAPA closure times

---

## SQL Query Highlights

```sql
-- OOS rate by test name
SELECT test_name,
       COUNT(*) AS total_tests,
       SUM(result_status = 'OOS') AS oos_count,
       ROUND(SUM(result_status = 'OOS') * 100.0 / COUNT(*), 2) AS oos_rate_pct
FROM quality_tests
GROUP BY test_name
ORDER BY oos_rate_pct DESC;

-- Batches with both OOS results AND open deviations (high-risk)
SELECT b.batch_id, b.product_name, b.batch_status,
       COUNT(DISTINCT t.test_id)      AS oos_tests,
       COUNT(DISTINCT d.deviation_id) AS open_deviations
FROM batches b
JOIN quality_tests t ON b.batch_id = t.batch_id AND t.result_status = 'OOS'
JOIN deviations d    ON b.batch_id = d.batch_id AND d.capa_status IN ('Open','In Progress')
GROUP BY b.batch_id, b.product_name, b.batch_status
ORDER BY open_deviations DESC;
```

---

## Author

**Preeti Rohilla** — [GitHub](https://github.com/preetirohilla181)
