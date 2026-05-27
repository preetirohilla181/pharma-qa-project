# Power BI Dashboard Setup Guide
## Pharma Batch Quality & Deviation Analysis

---

## Step 1 — Connect to MySQL

1. Open **Power BI Desktop** → **Get Data** → **MySQL database**
2. Enter:
   - Server: `localhost`
   - Database: `pharma_qa`
3. Select all three tables: `batches`, `quality_tests`, `deviations`
4. Click **Load**

> If the MySQL connector is not installed, Power BI will prompt you to download it.

---

## Step 2 — Set up the data model (Relationships)

Go to **Model view** and verify these relationships exist (Power BI usually auto-detects them):

| From table | Column | To table | Column | Cardinality |
|---|---|---|---|---|
| `quality_tests` | `batch_id` | `batches` | `batch_id` | Many → One |
| `deviations` | `batch_id` | `batches` | `batch_id` | Many → One |

- Both relationships should be **single-direction** (arrow pointing to `batches`).

---

## Step 3 — Apply the custom theme

**View** tab → **Themes** → **Browse for themes** → select `powerbi_theme.json`

---

## Step 4 — Create the Measures table

1. **Modeling** → **New Table** → paste: `Measures = ROW("x", 1)`
2. Hide the auto-created `x` column
3. In that table, create each measure from `dax_measures.dax`
   (Modeling → New Measure → paste the formula)

---

## Step 5 — Page 1: KPI Overview

**Layout (3 rows):**

```
Row 1 — KPI Cards (6 cards across)
┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐
│Total       │ │Approval    │ │Avg Yield % │ │OOS Rate %  │ │Total       │ │Open CAPAs  │
│Batches     │ │Rate %      │ │            │ │            │ │Deviations  │ │            │
└────────────┘ └────────────┘ └────────────┘ └────────────┘ └────────────┘ └────────────┘

Row 2 — Charts (3 columns)
┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────────┐
│  Batch Status        │  │  Batches by Product  │  │  Batches by Site     │
│  (Donut chart)       │  │  (Clustered bar)     │  │  (Clustered bar)     │
│  batch_status count  │  │  product_name / count│  │  site / count        │
└──────────────────────┘  └──────────────────────┘  └──────────────────────┘

Row 3 — Table
┌─────────────────────────────────────────────────────────────────────────┐
│  Batch detail table: batch_id | product_name | site | yield_pct | status│
│  (sorted by manufacturing_date desc, top 20 rows)                       │
└─────────────────────────────────────────────────────────────────────────┘
```

**Conditional formatting on the table:**
- `batch_status` column → Background colour:
  - Approved = `#D4EDDA` (green)
  - Rejected = `#F8D7DA` (red)
  - Under Review = `#FFF3CD` (amber)

---

## Step 6 — Page 2: Trend Analysis

```
Row 1 — Line chart (full width)
  Title: "Monthly Batch Production & Avg Yield"
  X axis: manufacturing_date (Month)
  Line 1: Total Batches   (left Y axis)
  Line 2: Avg Yield %     (right Y axis)

Row 2 — Two charts side by side
┌─────────────────────────────────┐  ┌─────────────────────────────────┐
│ OOS Count by Month              │  │ Approval Rate % by Month        │
│ (Line chart)                    │  │ (Line chart)                    │
│ X: test_date Month              │  │ X: manufacturing_date Month     │
│ Y: OOS Tests                    │  │ Y: Approval Rate %              │
└─────────────────────────────────┘  └─────────────────────────────────┘

Row 3 — Two charts side by side
┌─────────────────────────────────┐  ┌─────────────────────────────────┐
│ OOS Rate % by Test Name         │  │ Avg Yield by Product            │
│ (Horizontal bar, sorted desc)   │  │ (Horizontal bar, sorted asc)    │
│ Y: test_name                    │  │ Y: product_name                 │
│ X: OOS Rate %                   │  │ X: Avg Yield %                  │
└─────────────────────────────────┘  └─────────────────────────────────┘
```

---

## Step 7 — Page 3: Deviation & CAPA

```
Row 1 — KPI Cards (4 cards)
┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│Total         │ │Critical      │ │CAPA Closure  │ │Overdue       │
│Deviations    │ │Open CAPAs    │ │Rate %        │ │CAPAs         │
└──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘

Row 2 — Three charts
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│ Severity Split   │  │ Deviation Type   │  │ CAPA Status      │
│ (Donut chart)    │  │ (Clustered bar)  │  │ (Stacked bar     │
│ severity / count │  │ deviation_type / │  │  by severity)    │
│                  │  │ count            │  │                  │
└──────────────────┘  └──────────────────┘  └──────────────────┘

Row 3 — Two charts
┌─────────────────────────────────┐  ┌─────────────────────────────────┐
│ Monthly Deviation Trend         │  │ Avg Days to Close CAPA          │
│ (Stacked column by severity)    │  │ (Clustered bar by severity)     │
│ X: deviation_date Month         │  │ Y: Critical / Major / Minor     │
│ Y: count, stacked by severity   │  │ X: Avg Days to Close CAPA       │
└─────────────────────────────────┘  └─────────────────────────────────┘
```

**Conditional formatting — CAPA Status card:**
- If `Critical Open CAPAs > 0` → card background red (`#F8D7DA`)

---

## Step 8 — Add slicers (apply to all pages)

Add a **Sync Slicer** panel so these filter all pages:

| Slicer | Field | Type |
|--------|-------|------|
| Date range | `batches[manufacturing_date]` | Between |
| Product | `batches[product_name]` | Dropdown |
| Site | `batches[manufacturing_site]` | Dropdown |
| Dosage Form | `batches[dosage_form]` | List |

**View** → **Sync Slicers** → tick all pages for each slicer.

---

## Step 9 — Publish

1. **File** → **Publish** → **Publish to Power BI**
2. Choose your workspace
3. Share the link or export as PDF for your portfolio/README
