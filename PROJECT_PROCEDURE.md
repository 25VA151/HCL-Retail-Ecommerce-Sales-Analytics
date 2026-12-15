# HCL Retail E-Commerce Sales Analytics — End-to-End Project Procedure & Technical Documentation

**Project Root:** `C:\Users\HP\Desktop\Hcl Project`  
**GitHub Repository URL:** `https://github.com/25VA151/HCL-Retail-Ecommerce-Sales-Analytics`  
**Primary Source Dataset:** `data/raw/retail_customer_sales_dataset.csv` (`7,084` raw rows $\rightarrow$ `7,000` cleaned rows)

---

## Table of Contents

1. [Project Introduction and Overview](#1-project-introduction-and-overview)
2. [Problem Statement and Project Objectives](#2-problem-statement-and-project-objectives)
3. [Dataset Description](#3-dataset-description)
4. [Complete Project Folder Structure](#4-complete-project-folder-structure)
5. [Technologies and Tools Used](#5-technologies-and-tools-used)
6. [Data Loading and Python Data Cleaning](#6-data-loading-and-python-data-cleaning)
7. [Missing Values, Duplicate Handling and Data Validation](#7-missing-values-duplicate-handling-and-data-validation)
8. [Exploratory Data Analysis (EDA)](#8-exploratory-data-analysis-eda)
9. [Power Query and Data Transformation](#9-power-query-and-data-transformation)
10. [Power BI Data Modeling and Star Schema](#10-power-bi-data-modeling-and-star-schema)
11. [All DAX Measures and Their Formulas](#11-all-dax-measures-and-their-formulas)
12. [Power BI Dashboard Design and Visualizations](#12-power-bi-dashboard-design-and-visualizations)
13. [Advanced Analytics and Customer Segmentation](#13-advanced-analytics-and-customer-segmentation)
14. [SQL Implementation and Database Operations](#14-sql-implementation-and-database-operations)
15. [Important Business Insights and Recommendations](#15-important-business-insights-and-recommendations)
16. [Testing, Validation and Final Results](#16-testing-validation-and-final-results)
17. [GitHub Repository and Version Control](#17-github-repository-and-version-control)
18. [Complete Step-by-Step Procedure to Run the Project](#18-complete-step-by-step-procedure-to-run-the-project)
19. [Project Limitations and Future Scope](#19-project-limitations-and-future-scope)
20. [Final Conclusion](#20-final-conclusion)

---

## 1. Project Introduction and Overview

The **HCL Retail E-Commerce Sales Analytics** project is an end-to-end data analytics and business intelligence solution designed to transform raw, multi-format retail transactional data into clean, validated datasets, statistical summaries, RFM customer segments, relational database schemas, and an interactive Power BI semantic model and report (`powerbi/Hcl_Sales_Dashboard.pbip`).

Originally bootstrapped using a synthetic sample dataset (backed up in `data/backup_original/`), the active pipeline was updated to ingest **`data/raw/retail_customer_sales_dataset.csv`** (`7,084` rows × `24` columns across `2023-01-01` to `2024-12-31`). Across the `7,000` cleaned, unique orders (`1,576` customers, `25` products, `21,068` units), total net revenue is **`$76,731,189.27`** and total profit is **`$25,127,882.66`** (`32.75%` overall profit margin, `$10,961.60` Average Order Value).

---

## 2. Problem Statement and Project Objectives

### Problem Statement
Raw retail and e-commerce exports routinely contain duplicate transaction IDs, inconsistent region and gender labels, mixed date strings, missing delivery dates, out-of-range customer ages, corrupted discount percentages, and missing customer ratings. Analyzing raw data directly produces inflated revenue totals, broken time-series comparisons, and unreliable customer KPIs.

### Project Objectives
1. **Automate Data Cleaning & Auditing:** Build a deterministic Python/Pandas pipeline (`python/clean_and_eda.py`) that cleans all defects, isolates near-duplicate/invalid rows into `data/processed/quarantined_invalid_records.csv`, and validates all post-cleaning invariants.
2. **Conduct Exploratory & Advanced Analytics:** Generate category, regional, city, payment method, delivery mode, YoY, and RFM customer segmentation analytics (`python/advanced_analytics.py`).
3. **Model a Refreshable Power BI Star Schema:** Connect `data/processed/retail_ecommerce_sales_cleaned.csv` via Power Query M into a 4-table TMDL star schema (`Fact_Sales`, `Dim_Customers`, `Dim_Products`, `Dim_Date`) with `29` DAX measures (`_Measures`).
4. **Deliver a Multi-Page Interactive Power BI Report:** Configure `24` schema-validated PBIR visuals across `ExecutiveOverview` and `ProfitCustomerDeepDive`, styled with `powerbi/dashboard_theme.json`.
5. **Maintain Relational SQL & Git Readiness:** Provide Oracle SQL 3NF warehouse scripts (`sql/`) and clean Git/Git LFS configuration (`.gitignore`, `.gitattributes`).

---

## 3. Dataset Description

### Source & Backup Files
- **Active Raw Dataset:** `data/raw/retail_customer_sales_dataset.csv` — **`7,084` rows × `24` columns** (`1,340,243` bytes).
- **Cleaned Dataset:** `data/processed/retail_ecommerce_sales_cleaned.csv` — **`7,000` rows × `36` columns** (`0` nulls, `0` duplicate `order_id`s).
- **Quarantined Records:** `data/processed/quarantined_invalid_records.csv` — **`23` rows** (near-duplicate `Transaction_ID` format variants).
- **Original Dataset Backup:** `data/backup_original/` preserves the prior sample raw, cleaned, and quarantined CSVs (`retail_ecommerce_sales_sample_raw.csv`, `retail_ecommerce_sales_cleaned.csv`, `quarantined_invalid_records.csv`).

### Original 24 Raw Columns (`retail_customer_sales_dataset.csv`)

| # | Raw Column | Raw Type | Raw Quality Observations | Mapped Cleaned Column (`retail_ecommerce_sales_cleaned.csv`) |
|---:|---|---|---|---|
| 1 | `Transaction_ID` | String | `7,000` unique (`84` duplicate rows: `61` exact + `23` format variants) | `order_id` |
| 2 | `Customer_ID` | String | `1,576` unique IDs | `customer_id`, `customer_name` |
| 3 | `Order_Date` | String | `483` non-ISO mixed dates (`DD/MM/YYYY`, `DD-Mon-YYYY`, `MM-DD-YYYY`); `0` nulls | `order_date` (`YYYY-MM-DD`) + `order_year`, `order_quarter`, `order_month`, `order_month_name` |
| 4 | `Delivery_Date` | String | `106` missing; `469` non-ISO dates; `15` `Delivery_Date < Order_Date` | `ship_date` (`YYYY-MM-DD`) + `ship_days` |
| 5 | `Age` | Float | `142` missing; `6` invalid (`-12, -5, -1, 150, 180, 999`) | `age` (Int64, `[18–72]`) |
| 6 | `Gender` | String | `8` variants (`Female, Male, FEMALE, female, male, MALE, M, F`) | `gender` (`Female`, `Male`) |
| 7 | `Income` | Float | `253` missing; `9` high-income values `> 300,000` (max `1,750,890.41`) | `income` (Decimal) |
| 8 | `Region` | String | `12` variants (`West, East, South, North, east, south, north, Sth, WEST, Nort, west, NORTH`) | `region` (`East, North, South, West`) |
| 9 | `State` | String | `16` unique states | `state` |
| 10 | `City` | String | `48` unique cities | `city` |
| 11 | `Customer_Segment` | String | `3` segments (`Consumer, Corporate, Home Office`) | `segment` |
| 12 | `Product_Category` | String | `5` categories (`Electronics, Furniture, Clothing, Grocery, Office Supplies`) | `category` |
| 13 | `Product` | String | `25` unique products (1:1 with `Product_Category`) | `product_name` + derived `product_id` (`PRD-001`..`PRD-025`) |
| 14 | `Quantity` | Int64 | Range `1`–`10`; `0` nulls | `quantity` |
| 15 | `Unit_Price` | Float | Range `51.53`–`19,989.99`; varies per transaction | `unit_price` |
| 16 | `Discount` | Float | `71` missing; `6` invalid (`-0.2, -0.1, 1.1, 1.2, 1.5, 2.0`) | `discount` (`[0.00–0.50]`) |
| 17 | `Sales` | Float | Range `28.70`–`122,950.97`; `0` nulls, `0` non-positive | `total_sales` + derived `gross_sales`, `discount_amount` |
| 18 | `Cost` | Float | Range `19.53`–`81,532.80`; `0` nulls | `total_cost` + derived `unit_cost` |
| 19 | `Profit` | Float | Range `9.17`–`47,233.61` (`Sales - Cost`) | `profit` + derived `profit_margin_pct` |
| 20 | `Payment_Method` | String | `5` methods (`Cash on Delivery, UPI, Debit Card, Credit Card, Net Banking`) | `payment_method` |
| 21 | `Delivery_Mode` | String | `3` modes (`Standard, Express, Same-Day`) | `delivery_mode` |
| 22 | `Customer_Rating` | Float | `428` missing; range `1.0`–`5.0` | `customer_rating` |
| 23 | `Satisfaction_Level` | String | `179` missing (`Low, Medium, High`) | `satisfaction_level` |
| 24 | `Returned` | String | `2` values (`No`, `Yes`) | `returned` |

---

## 4. Complete Project Folder Structure

```text
Hcl Project/
├── .gitattributes                               # Git LFS rule for *.pbix
├── .gitignore                                   # Excludes cache, secrets, logs, temp files
├── PROJECT_PROCEDURE.md                         # Master project procedure (Markdown)
├── PROJECT_PROCEDURE.pdf                        # Master project procedure (PDF)
├── README.md                                    # Project overview & instructions
├── requirements.txt                             # Python package dependencies
├── data/
│   ├── raw/
│   │   ├── retail_customer_sales_dataset.csv    # Active raw dataset (7,084 x 24)
│   │   └── retail_ecommerce_sales_sample_raw.csv# Legacy synthetic raw dataset
│   ├── processed/
│   │   ├── retail_ecommerce_sales_cleaned.csv   # Active cleaned dataset (7,000 x 36)
│   │   └── quarantined_invalid_records.csv      # 23 near-duplicate Transaction_IDs
│   └── backup_original/                         # Full backup of initial phase CSVs
├── python/
│   ├── clean_and_eda.py                         # Main Phase 1 cleaning, validation & EDA script
│   ├── advanced_analytics.py                    # RFM segmentation, geo & trend CSV exporter
│   ├── generate_dashboard_mockups.py            # Renders PNG dashboard layout previews
│   ├── generate_sample_data.py                  # Legacy synthetic data generator
│   ├── oracle_csv_loader.py                     # Optional Python oracledb loader
│   ├── validate_phase2_sql.py                   # Legacy SQL/3NF validator (initial 30-col schema)
│   └── sales_cleaning_and_eda.ipynb             # Executed Jupyter Notebook (from initial phase)
├── powerbi/
│   ├── Hcl_Sales_Dashboard.pbip                 # Power BI Project entry point
│   ├── Hcl_Sales_Dashboard.SemanticModel/       # TMDL model (Fact_Sales, Dim_*, _Measures)
│   ├── Hcl_Sales_Dashboard.Report/              # PBIR v4.0 report (2 pages, 24 visuals)
│   ├── power_query_m_scripts.pq                 # Power Query M scripts (CSV, Oracle & Dimensions)
│   ├── dax_measures.dax                         # Complete DAX measure definitions
│   ├── dashboard_theme.json                     # Corporate theme JSON
│   └── powerbi_dashboard_blueprint.md           # Build & layout specification
├── sql/                                         # Oracle SQL scripts (authored for initial 30-col schema)
│   ├── 01_schema_ddl.sql .. 06_powerbi_views.sql, 02_load_cleaned_data.ctl, run_all_oracle.sql
├── reports/
│   ├── data_quality_report.md, before_after_cleaning_summary.md/.csv, eda_summary.md
│   ├── business_insights_and_recommendations.md, phase2_sql_validation_report.md
│   ├── FINAL_PROJECT_VALIDATION_REPORT.md
│   ├── 01..05_*.png                             # Cleaning, EDA & Segmentation charts
│   └── exports/                                 # 7 analytical CSV exports
├── documentation/
│   ├── data_dictionary.md, oracle_setup_guide.md, project_architecture.md
├── screenshots/
│   ├── 01_executive_dashboard_mockup.png
│   └── 02_profit_and_channel_analysis_mockup.png
└── HCL_Submission/
    └── HCL_Retail_Ecommerce_Sales_Analytics_Project_Report.pdf  # Prior submission PDF (initial dataset)
```

---

## 5. Technologies and Tools Used

| Technology / Tool | Version / Components | Purpose in Project |
|---|---|---|
| **Python** | Python `3.13.14` | Pipeline automation, validation, analytics, PDF generation |
| **Pandas & NumPy** | `pandas 3.1.2`, `numpy 2.5.5` | Ingestion, cleaning, date parsing, RFM scoring, aggregations |
| **Matplotlib & Seaborn** | `matplotlib 3.11.2`, `seaborn 0.13.2` | Cleaning comparison, EDA trends, segmentation/geo & dashboard mockup PNGs |
| **Jupyter / nbconvert** | `jupyter 1.1.1`, `nbformat 5.11.1`, `nbconvert 7.18.0` | Interactive notebook execution |
| **Power BI Desktop** | Microsoft Store `2.160.1233.0` (`PBIP`, `TMDL`, `PBIR v4.0`) | Semantic model, Star Schema, DAX measures, 2-page interactive report |
| **Power Query (M) & DAX** | `power_query_m_scripts.pq`, `dax_measures.dax` | Refreshable CSV ingestion, dimension shaping, 29 KPI/time-intelligence measures |
| **Oracle SQL (Design)** | DDL, SQL*Loader `.ctl`, `MERGE`, Window Functions, Views | 3NF warehouse scripts (`sql/`) prepared for Oracle 19c/21c/23ai/XE |
| **Git & Git LFS** | `git 2.52.0.windows.1`, `git-lfs 3.7.1` | Version control, `.gitignore`, LFS tracking for `*.pbix` |
| **ReportLab & pypdf** | `reportlab 5.1.3`, `pypdf 7.3.1` | Automated corporate PDF generation & programmatic page verification |

---

## 6. Data Loading and Python Data Cleaning

The core cleaning pipeline lives in **`python/clean_and_eda.py`**. Its step-by-step execution sequence is:

1. **Load Raw CSV:** Reads `data/raw/retail_customer_sales_dataset.csv` (`7,084` rows × `24` columns) with UTF-8 encoding and snapshots the **Before Cleaning** profile (`profile_dataset()`).
2. **Column Mapping & Whitespace Trimming:** Maps raw headers (`Transaction_ID` $\rightarrow$ `order_id`, `Sales` $\rightarrow$ `total_sales`, `Cost` $\rightarrow$ `total_cost`, `Delivery_Date` $\rightarrow$ `ship_date`, etc.) and strips leading/trailing whitespace across all string fields.
3. **Text & Date Standardization (Pre-Deduplication):**
   - `normalize_region()`: Maps `12` messy labels (`sth` $\rightarrow$ `South`, `nort` $\rightarrow$ `North`, `east`/`WEST` $\rightarrow$ `East`/`West`) into `4` canonical regions.
   - `normalize_gender()`: Maps `8` variants (`M`, `F`, `MALE`, `female`, etc.) into `Female` and `Male`.
   - `parse_mixed_date()`: Parses mixed formats (`%Y-%m-%d`, `%d/%m/%Y`, `%d-%b-%Y`, `%m-%d-%Y`, `%Y/%m/%d`) into `Timestamp` objects (`0` unparseable `Order_Date` values; `0` unparseable non-null `Delivery_Date` values).
4. **SKU ID & Customer Name Enrichment:** Generates deterministic `product_id` (`PRD-001` through `PRD-025`) sorted by `(category, product_name)`, and sets `customer_name = customer_id` (avoiding fabricated customer names).
5. **Financial & Calendar Derived Fields:**
   - `gross_sales = round(unit_price * quantity, 2)`
   - `discount_amount = round(gross_sales - total_sales, 2)`
   - `unit_cost = round(total_cost / quantity, 2)`
   - `profit = round(total_sales - total_cost, 2)`
   - `profit_margin_pct = round((profit / total_sales) * 100, 2)`
   - Calendar attributes: `order_year`, `order_quarter`, `order_month`, `order_month_name`, `ship_days`, plus `data_source = "retail_customer_sales_dataset.csv"`.
6. **Export:** Outputs `data/processed/retail_ecommerce_sales_cleaned.csv` (`7,000` rows × `36` columns), `data/processed/quarantined_invalid_records.csv` (`23` rows), Markdown/CSV reports, and 4 PNG charts.

---

## 7. Missing Values, Duplicate Handling and Data Validation

### Duplicate Handling & Quarantine
- **Exact Duplicate Rows:** `61` exact duplicate rows removed (`df_raw.duplicated(keep="first")`).
- **Near-Duplicate `Transaction_ID` Rows:** `23` duplicate `Transaction_ID` rows (differing only in date string formatting or casing) isolated to `data/processed/quarantined_invalid_records.csv` with `quarantine_reason = "Duplicate Transaction_ID (near-duplicate format variant)"`.
- **Unrecoverable Invalid Rows:** `0` rows had non-positive `Sales`, non-positive `Quantity`, negative `Cost`, or unparseable `Order_Date`.
- **Exact Row Reconciliation:** `7,084` raw rows $-$ `61` exact duplicates $-$ `23` quarantined near-duplicates $=$ **`7,000` cleaned unique transactions**.

### Missing & Invalid Value Resolution

| Column | Raw Defect Count | Applied Cleaning Rule |
|---|---:|---|
| `Delivery_Date` | `106` missing (`105` post-dedup) + `15` `Delivery_Date < Order_Date` | Imputed/corrected using median lead days grouped by `delivery_mode` |
| `Discount` | `71` missing + `6` invalid (`-0.2, -0.1, 1.1, 1.2, 1.5, 2.0`; `76` post-dedup) | Recovered via `round(1 - Sales / (Unit_Price * Quantity), 2)` clipped to `[0.00, 0.99]` |
| `Age` | `142` missing + `6` invalid (`-12, -5, -1, 150, 180, 999`) | Cleared out-of-range values to `NaN` and imputed with median age (`[18–72]`) |
| `Income` | `253` missing | Imputed with median `Income` (rounded to 2 decimals) |
| `Customer_Rating` | `428` missing | Imputed with median rating |
| `Satisfaction_Level` | `179` missing | Imputed with modal `Satisfaction_Level` |

### Before-and-After Summary & Automated Validation Checks (`9 / 9 PASSED`)
- **Total Missing Cells:** `1,179` $\rightarrow$ **`0`**
- **Total Sales (`$`):** `$77,519,271.09` (before dedup) $\rightarrow$ **`$76,731,189.27`** (`Max diff vs formula = $0.0000`)
- **Total Profit (`$`):** `$25,377,723.27` (before dedup) $\rightarrow$ **`$25,127,882.66`** (`Max diff vs Sales - Cost = $0.0000`)
- All `9` assertions in `validate_cleaned_dataset()` (`Row Count`, `Zero Nulls`, `Zero Duplicate Transaction_IDs`, `ISO Dates & Delivery >= Order`, `Age [18-72] & Discount [0.00-0.50]`, `4 Regions`, `2 Genders`, `Sales Formula`, `Profit Formula`) **PASSED**.

![Before vs After Data Cleaning](reports/01_data_cleaning_comparison.png)

---

## 8. Exploratory Data Analysis (EDA)

### Overall KPI Summary (`reports/eda_summary.md`)
- **Date Coverage:** `2023-01-01` to `2024-12-31`
- **Total Revenue (Net Sales):** `$76,731,189.27`
- **Total Cost:** `$51,603,306.61`
- **Total Profit:** `$25,127,882.66` (`32.75%` Overall Profit Margin)
- **Unique Orders:** `7,000` | **Unique Customers:** `1,576` | **Total Units Sold:** `21,068` | **Average Order Value (AOV):** `$10,961.60`

### Category & Regional Breakdown

| Dimension | Group | Orders | Units Sold | Total Sales ($) | Total Profit ($) | Margin % | Share % |
|---|---|---:|---:|---:|---:|---:|---:|
| Category | Electronics | 1,975 | 5,974 | $37,639,557.39 | $12,352,219.50 | 32.82% | 49.05% |
| Category | Furniture | 979 | 2,961 | $26,057,893.88 | $8,547,604.77 | 32.80% | 33.96% |
| Category | Clothing | 1,533 | 4,563 | $7,781,680.39 | $2,521,027.84 | 32.40% | 10.14% |
| Category | Grocery | 1,669 | 5,087 | $2,685,875.10 | $874,840.19 | 32.57% | 3.50% |
| Category | Office Supplies | 844 | 2,483 | $2,566,182.51 | $832,190.36 | 32.43% | 3.34% |
| Region | East | 1,765 | 5,357 | $20,018,192.35 | $6,607,664.00 | 33.01% | 26.09% |
| Region | West | 1,798 | 5,388 | $19,758,995.56 | $6,472,920.07 | 32.76% | 25.75% |
| Region | South | 1,761 | 5,334 | $18,890,109.55 | $6,177,763.05 | 32.70% | 24.62% |
| Region | North | 1,676 | 4,989 | $18,063,891.81 | $5,869,535.54 | 32.49% | 23.54% |

### Payment Method, Delivery Mode, Returns & Top 10 Products
- **Payment Methods:** `Cash on Delivery` (`1,408` orders, `$16,275,494.33`), `UPI` (`1,405`, `$15,813,740.86`), `Debit Card` (`1,417`, `$15,496,237.98`), `Credit Card` (`1,337`, `$14,633,147.27`), `Net Banking` (`1,433`, `$14,512,568.83`).
- **Delivery Modes:** `Standard` (`4,249` orders, `$46,995,718.32`, `5.65` avg days), `Express` (`2,055`, `$21,716,641.57`, `5.64` avg days), `Same-Day` (`696`, `$8,018,829.38`, `5.78` avg days).
- **Return Rate:** `880` returned orders (`12.57%`, `$9,037,760.77` sales) vs. `6,120` non-returned (`$67,693,428.50`).
- **Top 5 Products by Revenue:** `LED Monitor` (`$7,859,851.28`), `Wireless Mouse` (`$7,742,278.92`), `USB-C Hub` (`$7,523,589.74`), `Laptop Stand` (`$7,347,640.69`), `Bluetooth Speaker` (`$7,166,196.76`), followed by `Filing Cabinet`, `Study Table`, `Bean Bag`, `Office Chair`, and `Bookshelf`.

![Category and Regional Performance](reports/02_eda_revenue_profit_by_category_region.png)

![Monthly Sales & Profit Trend](reports/03_eda_monthly_sales_profit_trend.png)

---

## 9. Power Query and Data Transformation

Power Query M scripts are stored in **`powerbi/power_query_m_scripts.pq`** and embedded directly as `partition ... = m` blocks inside `powerbi/Hcl_Sales_Dashboard.SemanticModel/definition/tables/*.tmdl`.

1. **`Fact_Sales` (Refreshable CSV Connection):**
   - Uses `Csv.Document(File.Contents("C:\Users\HP\Desktop\Hcl Project\data\processed\retail_ecommerce_sales_cleaned.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv])`.
   - Promotes headers (`Table.PromoteHeaders`) and enforces explicit types across all `36` columns (`type date` for `order_date`/`ship_date`; `Currency.Type` for `unit_price`, `income`, `gross_sales`, `discount_amount`, `total_sales`, `unit_cost`, `total_cost`, `profit`; `Int64.Type` for `order_year`, `ship_days`, `age`, `quantity`; `type number` for `discount`, `profit_margin_pct`, `customer_rating`; `type text` for keys and attributes).
   - Clicking **Home → Refresh** in Power BI Desktop automatically reloads any updated rows from the cleaned CSV.
2. **`Dim_Customers` (Modal Segment Deduplication):**
   - Because raw transactions sometimes assign different `Customer_Segment` labels to the same `Customer_ID` (`3,419` pairs across `1,576` customers), Power Query groups by `{"customer_id", "customer_name", "segment"}`, counts occurrences (`Table.RowCount`), sorts descending by `Cnt`, and runs `Table.Distinct(Sorted, {"customer_id"})` so each of the `1,576` customers maps to one deterministic primary segment.
3. **`Dim_Products`:**
   - Extracts `{"product_id", "product_name", "category", "unit_price", "unit_cost"}` and deduplicates on `{"product_id"}` (`25` unique SKUs).
4. **`Dim_Date` (Dynamic Calendar Table):**
   - Computes `StartDate = Date.StartOfYear(List.Min(Fact_Sales[order_date]))` (`2023-01-01`) and `EndDate = Date.EndOfYear(List.Max(Fact_Sales[order_date]))` (`2024-12-31`), generating a continuous daily calendar (`Date`, `Year`, `Quarter Number`, `Quarter`, `Month Number`, `Month Name`, `Year-Month`, `Day Name`) that expands automatically when new years are added.

---

## 10. Power BI Data Modeling and Star Schema

The semantic model (`powerbi/Hcl_Sales_Dashboard.SemanticModel/definition/`) follows a **Star Schema** (`model.tmdl` with `discourageImplicitMeasures` and `__PBI_TimeIntelligenceEnabled = 1`):

- **Fact Table:** `Fact_Sales` (`7,000` rows × `36` columns)
- **Dimension Tables:**
  - `Dim_Customers` (`1,576` unique customers; `isKey` on `customer_id`)
  - `Dim_Products` (`25` unique SKUs; `isKey` on `product_id`; `Product Hierarchy`: `Category` $\rightarrow$ `Product`)
  - `Dim_Date` (`731` daily rows across `2023–2024`; `dataCategory: Time`; `isKey` on `Date`; `Month Name` sorted by `Month Number`; `Calendar Hierarchy`: `Year` $\rightarrow$ `Quarter` $\rightarrow$ `Year-Month` $\rightarrow$ `Date`)
- **Dedicated Measure Table:** `_Measures` (`29` explicit DAX measures; `DummyColumn` hidden)
- **Relationships (`relationships.tmdl` — Many-to-One, Single Cross-Filter Direction):**
  - `Fact_Sales[order_date]` (`*`) $\rightarrow$ `Dim_Date[Date]` (`1`)
  - `Fact_Sales[customer_id]` (`*`) $\rightarrow$ `Dim_Customers[customer_id]` (`1`)
  - `Fact_Sales[product_id]` (`*`) $\rightarrow$ `Dim_Products[product_id]` (`1`)

---

## 11. All DAX Measures and Their Formulas

All `29` DAX measures defined in **`powerbi/dax_measures.dax`** and **`_Measures.tmdl`**:

| # | Measure Name | DAX Formula | Format / Purpose |
|---:|---|---|---|
| 1 | `Total Revenue` | `SUM ( 'Fact_Sales'[total_sales] )` | `\$#,0.00` — Primary net revenue KPI |
| 2 | `Total Profit` | `SUM ( 'Fact_Sales'[profit] )` | `\$#,0.00` — Primary net profit KPI |
| 3 | `Total Orders` | `DISTINCTCOUNT ( 'Fact_Sales'[order_id] )` | `#,0` — Unique transaction count |
| 4 | `Total Customers` | `DISTINCTCOUNT ( 'Fact_Sales'[customer_id] )` | `#,0` — Active unique customers |
| 5 | `Total Quantity` | `SUM ( 'Fact_Sales'[quantity] )` | `#,0` — Total units sold |
| 6 | `Total Quantity Sold` | `[Total Quantity]` | `#,0` — Backward-compatible alias |
| 7 | `Profit Margin` | `DIVIDE ( [Total Profit], [Total Revenue], 0 )` | `0.00%` — Overall net margin % |
| 8 | `Gross Revenue` | `SUM ( 'Fact_Sales'[gross_sales] )` | `\$#,0.00` — Pre-discount revenue |
| 9 | `Total Cost` | `SUM ( 'Fact_Sales'[total_cost] )` | `\$#,0.00` — Total COGS |
| 10 | `Total Discount Given` | `SUM ( 'Fact_Sales'[discount_amount] )` | `\$#,0.00` — Total discount value |
| 11 | `Average Discount %` | `AVERAGE ( 'Fact_Sales'[discount] )` | `0.00%` — Mean line discount |
| 12 | `Average Order Value (AOV)` | `DIVIDE ( [Total Revenue], [Total Orders], 0 )` | `\$#,0.00` — Revenue per order |
| 13 | `Avg Shipping Lead Time (Days)` | `AVERAGE ( 'Fact_Sales'[ship_days] )` | `0.00` — Mean delivery lead time |
| 14 | `Revenue LY` | `CALCULATE ( [Total Revenue], SAMEPERIODLASTYEAR ( 'Dim_Date'[Date] ) )` | `\$#,0.00` — Prior-year revenue |
| 15 | `YoY Revenue Variance` | `[Total Revenue] - [Revenue LY]` | `\$#,0.00` — Annual dollar delta |
| 16 | `YoY Revenue Growth %` | `DIVIDE ( [Total Revenue] - [Revenue LY], [Revenue LY], BLANK () )` | `0.00%` — Annual % growth |
| 17 | `Profit LY` | `CALCULATE ( [Total Profit], SAMEPERIODLASTYEAR ( 'Dim_Date'[Date] ) )` | `\$#,0.00` — Prior-year profit |
| 18 | `YoY Profit Growth %` | `DIVIDE ( [Total Profit] - [Profit LY], [Profit LY], BLANK () )` | `0.00%` — Annual profit growth % |
| 19 | `Revenue MoM Variance` | `VAR PrevMonthRev = CALCULATE ( [Total Revenue], DATEADD ( 'Dim_Date'[Date], -1, MONTH ) ) RETURN [Total Revenue] - PrevMonthRev` | `\$#,0.00` — Month-over-month delta |
| 20 | `Revenue MoM Growth %` | `VAR PrevMonthRev = CALCULATE ( [Total Revenue], DATEADD ( 'Dim_Date'[Date], -1, MONTH ) ) RETURN DIVIDE ( [Total Revenue] - PrevMonthRev, PrevMonthRev, BLANK () )` | `0.00%` — Month-over-month % growth |
| 21 | `YTD Revenue` | `TOTALYTD ( [Total Revenue], 'Dim_Date'[Date] )` | `\$#,0.00` — Year-to-date revenue |
| 22 | `YTD Profit` | `TOTALYTD ( [Total Profit], 'Dim_Date'[Date] )` | `\$#,0.00` — Year-to-date profit |
| 23 | `Revenue Share %` | `DIVIDE ( [Total Revenue], CALCULATE ( [Total Revenue], ALLSELECTED ( 'Fact_Sales' ) ), 0 )` | `0.00%` — Share of filtered revenue |
| 24 | `Product Revenue Rank` | `RANKX ( ALLSELECTED ( 'Dim_Products'[product_name] ), [Total Revenue], , DESC, DENSE )` | `0` — Dynamic SKU rank |
| 25 | `Customer Revenue Rank` | `RANKX ( ALLSELECTED ( 'Dim_Customers'[customer_name] ), [Total Revenue], , DESC, DENSE )` | `0` — Dynamic customer rank |
| 26 | `Is Top 10 Product` | `IF ( [Product Revenue Rank] <= 10, 1, 0 )` | `0` — Top 10 Products visual filter |
| 27 | `Is Top 10 Customer` | `IF ( [Customer Revenue Rank] <= 10, 1, 0 )` | `0` — Top 10 Customers visual filter |
| 28 | `Profit Margin Status Color` | `SWITCH ( TRUE (), [Profit Margin] >= 0.45, "#1B9E77", [Profit Margin] >= 0.35, "#2B5C8F", "#D95F02" )` | Hex color for conditional formatting |
| 29 | `Selected Filters Subtitle` | `VAR SelRegion = IF ( ISFILTERED ( 'Fact_Sales'[region] ), CONCATENATEX ( VALUES ( 'Fact_Sales'[region] ), 'Fact_Sales'[region], ", " ), "All Regions" ) VAR SelCat = IF ( ISFILTERED ( 'Dim_Products'[category] ), CONCATENATEX ( VALUES ( 'Dim_Products'[category] ), 'Dim_Products'[category], ", " ), "All Categories" ) RETURN "Region: " & SelRegion & "  \|  Category: " & SelCat` | Dynamic filter banner text |

---

## 12. Power BI Dashboard Design and Visualizations

Configured in **`powerbi/Hcl_Sales_Dashboard.Report/definition/`** (`1280 × 720` canvas) using **`powerbi/dashboard_theme.json`** (`Retail & E-Commerce Executive Theme` with `#1E4E79` primary navy, `#2CA02C` profit green, `#F7F9FC` canvas, rounded `8px` card borders, and outer shadows):

- **Page 1 — `ExecutiveOverview` (`13` PBIR visuals):**
  - **4 Synced Slicers:** `Order Date` (`Dim_Date[Date]`), `Category` (`Dim_Products[category]`), `Product` (`Dim_Products[product_name]`), `Region` (`Fact_Sales[region]`), synced across pages via `syncGroup`.
  - **5 KPI Cards:** `Total Revenue`, `Total Orders`, `Total Customers`, `Average Order Value`, `Total Profit`.
  - **4 Analytical Charts:** `Monthly Revenue & Profit Trend` (`lineChart`), `Sales & Profit by Category` (`clusteredBarChart`), `Regional Sales & Profit Performance` (`clusteredColumnChart`), `Top 10 Products by Revenue` (`clusteredBarChart` filtered by `Is Top 10 Product = 1`).
- **Page 2 — `ProfitCustomerDeepDive` (`11` PBIR visuals):**
  - **4 Synced Slicers** (matching Page 1) + **4 KPI Cards** (`Total Profit`, `Profit Margin %`, `Total Quantity Sold`, `Total Revenue`).
  - **3 Deep-Dive Charts:** `Profit Analysis by Product` (`clusteredBarChart` updated from `sub_category` to `Dim_Products[product_name]`), `Customer Segmentation (Revenue & Profit)` (`clusteredColumnChart` on `Dim_Customers[segment]`), `Top 10 Customers by Revenue` (`clusteredBarChart` filtered by `Is Top 10 Customer = 1`).

> **Note on Screenshots & `.pbix`:** The figures below (`screenshots/01_executive_dashboard_mockup.png` and `screenshots/02_profit_and_channel_analysis_mockup.png`) are Python-rendered visual previews built directly from the verified `7,000`-row dataset matching the Power BI layout. Live interactive `.pbix` saving requires opening `powerbi/Hcl_Sales_Dashboard.pbip` in Power BI Desktop, refreshing, and saving `Hcl_Sales_Dashboard.pbix`.

![Executive Overview Dashboard Mockup](screenshots/01_executive_dashboard_mockup.png)

![Profit, Customer & Channel Deep-Dive Mockup](screenshots/02_profit_and_channel_analysis_mockup.png)

---

## 13. Advanced Analytics and Customer Segmentation

Implemented in **`python/advanced_analytics.py`**, generating `7` analytical CSV exports inside `reports/exports/`:

1. **RFM & Customer Value Tiers (`customer_segmentation_rfm.csv`, `1,576` customers):**
   - **Platinum (`>= $70,000`):** `367` customers | `$37,945,631.07` revenue | `$12,387,216.35` profit
   - **Gold (`$40,000 – $69,999`):** `434` customers | `$23,342,528.98` revenue | `$7,702,645.36` profit
   - **Silver (`$20,000 – $39,999`):** `371` customers | `$11,027,741.02` revenue | `$3,599,733.27` profit
   - **Standard (`< $20,000`):** `404` customers | `$4,415,288.20` revenue | `$1,438,287.68` profit
2. **Customer Segment Breakdown:**
   - *Transaction-level (`Fact_Sales[segment]`):* `Consumer` (`3,840` orders, `$41.72M`), `Corporate` (`2,114` orders, `$23.55M`), `Home Office` (`1,046` orders, `$11.46M`).
   - *Modal-customer level (`Dim_Customers[segment]`):* `Consumer` (`1,178` customers, `$60.61M`), `Corporate` (`326` customers, `$13.29M`), `Home Office` (`72` customers, `$2.83M`).
3. **Geographic Analysis (`region_performance.csv`, `city_performance.csv`):**
   - Covers `4` regions and `48` cities; top city is **`Mumbai` (`West`)** with **`$2,111,476.39`** across `160` orders, followed by `Durgapur` (`$2,066,570.53`) and `Cuttack` (`$1,970,646.97`).
4. **YoY Trends (`yearly_yoy_trends.csv`):**
   - **2023:** `3,525` orders | `$38,655,639.29` sales | `$12,509,509.31` profit (`32.36%` margin)
   - **2024:** `3,475` orders | `$38,075,549.98` sales (`-1.50%` YoY) | `$12,618,373.35` profit (`33.14%` margin)

![Customer Segmentation & Geographic Analysis](reports/05_customer_segmentation_and_geography.png)

---

## 14. SQL Implementation and Database Operations

The `sql/` folder contains a complete Oracle Database warehouse implementation (`01_schema_ddl.sql`, `02_load_cleaned_data.ctl`, `03_etl_populate_tables.sql`, `04_sql_feature_demos.sql`, `05_business_analysis_queries.sql`, `06_powerbi_views.sql`, `run_all_oracle.sql`) plus `python/oracle_csv_loader.py` and `python/validate_phase2_sql.py`:

- **Schema Architecture (`01_schema_ddl.sql`):** Staging table `STG_RETAIL_SALES` + 3NF normalized tables `CUSTOMERS` (`PK: customer_id`), `PRODUCTS` (`PK: product_id`), `ORDERS` (`PK: order_id`, `FK: customer_id`), `SALES` (`PK: sale_id`, `FK: order_id`, `FK: product_id`), plus `9` analytical indexes.
- **Data Ingestion (`02_load_cleaned_data.ctl`, `03_etl_populate_tables.sql`):** SQL*Loader control file and idempotent `MERGE` ETL statements.
- **SQL Demonstrations & Business Views (`04`–`06_*.sql`):** Covers `SELECT/WHERE/ORDER BY`, `GROUP BY/HAVING`, `INNER/LEFT JOIN`, scalar/correlated subqueries, aggregate functions, window functions (`RANK`, `DENSE_RANK`, `LAG`, running `SUM() OVER`), and `6` `VW_PBI_*` views.
- **IMPORTANT STATUS DISCLOSURE:**
  1. Live Oracle Database (`sqlplus`, `sqlldr`, `OracleService`) is **not installed** on this workstation, so no scripts have been executed against a live Oracle server.
  2. The `sql/` scripts and `python/validate_phase2_sql.py` were authored and validated against the **original 30-column dataset schema** (`sub_category`, `sales_channel`, `ship_mode`) prior to uploading `retail_customer_sales_dataset.csv` (`36` columns, which uses `delivery_mode`, `payment_method`, `age`, `gender`, `income`, `state`, `customer_rating`, `satisfaction_level`, `returned` without `sub_category`). They were intentionally preserved unmodified and require DDL/ETL column alignment before loading the new dataset into Oracle.

---

## 15. Important Business Insights and Recommendations

### Key Business Insights
1. **Electronics & Furniture Dominate Revenue:** `Electronics` (`$37.64M`, `49.05%`) and `Furniture` (`$26.06M`, `33.96%`) together generate **`83.01%`** of total revenue and **`82.97%`** of profit.
2. **Uniform Margin Stability:** Profit margins remain consistent across categories (`32.40%–32.82%`), regions (`32.49%–33.01%`), and years (`32.36%` in 2023 improving to `33.14%` in 2024 despite a `-1.50%` top-line dip).
3. **Top-Tier Customer Concentration:** `Platinum` (`367`) and `Gold` (`434`) accounts represent `50.8%` of customers (`801 / 1,576`) yet generate **`$61,288,160.05` (`79.87%` of total revenue)**.
4. **Balanced Omnichannel Payment & Regional Footprint:** All 5 payment methods contribute `$14.51M–$16.28M` (`Cash on Delivery` slightly ahead at `$16.28M`), and all 4 regions fall within `23.54%–26.09%` share.
5. **Return Exposure:** `880` orders (`12.57%`) were returned, representing **`$9,037,760.77`** in sales value.

### Actionable Recommendations
1. **Protect Electronics & Furniture Momentum:** Bundle high-demand `LED Monitor`, `Wireless Mouse`, and `USB-C Hub` SKUs with `Furniture` (`Filing Cabinet`, `Study Table`) for B2B `Corporate` accounts.
2. **VIP Retention for Platinum/Gold Cohorts:** Target the `801` Platinum and Gold customers (`79.87%` of revenue) with tiered loyalty rewards and dedicated account outreach.
3. **Audit Return Drivers & Delivery Lead Times:** Average delivery lead time is `~5.64–5.78` days across all `3` delivery modes (`Standard`, `Express`, `Same-Day`); inspect SLA fulfillment on `Express`/`Same-Day` orders and high-return SKUs to cut the `12.57%` return rate.
4. **Expand High-Performing City Playbooks:** Replicate digital payment incentives (`UPI`, `Debit Card`) in top cities (`Mumbai`, `Durgapur`, `Cuttack`) across `North` region metros.

---

## 16. Testing, Validation and Final Results

| Suite / Artifact | Verification Performed | Status | Verified Result |
|---|---|---|---|
| `python/clean_and_eda.py` | Executed end-to-end (`9` assertions) | **PASS (9/9)** | `7,084` raw $\rightarrow$ `7,000` cleaned (`0` nulls, `0` dups); `$76,731,189.27` Sales; `$25,127,882.66` Profit |
| `python/advanced_analytics.py` | Executed end-to-end | **PASS** | `7` CSVs in `reports/exports/`; `1,576` RFM customers; `05_customer_segmentation_and_geography.png` |
| `python/generate_dashboard_mockups.py` | Executed + visually inspected PNGs | **PASS** | `screenshots/01_executive_dashboard_mockup.png` & `02_*.png` |
| Power BI PBIP / PBIR / TMDL | Validated against official Microsoft JSON schemas + TMDL cross-check | **PASS (24/24 visuals, 9/9 manifests)** | `Fact_Sales` (`36` cols), `Dim_Customers` (`1,576`), `Dim_Products` (`25`), `Dim_Date` (`2023–2024`), `29` DAX measures |
| Power BI Desktop `.pbix` | Interactive GUI refresh & `.pbix` save | **PENDING** | Non-interactive shell (`MainWindowHandle = 0`); open `.pbip`, Refresh, Save As `.pbix` |
| Oracle SQL (`sql/*.sql`) | Live Oracle DB execution & 36-col update | **PENDING** | No Oracle server installed; scripts reflect initial 30-col schema |

---

## 17. GitHub Repository and Version Control

- **Repository URL:** `https://github.com/25VA151/HCL-Retail-Ecommerce-Sales-Analytics`
- **Local Git Commits Observed (`main` branch):**
  - `e9c07eb` — `Complete Retail E-Commerce Sales Analytics Project with Power BI Dashboard`
  - `20664ab` — `Add complete 2-page PBIR visuals and slicers to Hcl_Sales_Dashboard.pbip`
- **Repository Hygiene:** `.gitignore` excludes `__pycache__/`, `*.py[cod]`, `.ipynb_checkpoints/`, `.env`, credentials, `*.log`, `*.bad`, `*.tmp`, and Power BI local caches; `.gitattributes` configures Git LFS (`3.7.1`) for `*.pbix`.
- **Pending Git Action:** The working tree currently holds the uncommitted dataset update (`retail_customer_sales_dataset.csv`, updated Power BI/Python files, `data/backup_original/`, `HCL_Submission/`, and `PROJECT_PROCEDURE.*`), and `git remote -v` shows no local `origin` remote configured in this workspace—stage, commit, and push to `origin` after saving `Hcl_Sales_Dashboard.pbix`.

---

## 18. Complete Step-by-Step Procedure to Run the Project

Open PowerShell in `C:\Users\HP\Desktop\Hcl Project`:

```powershell
# Step 1: Install required Python packages
C:\Users\HP\AppData\Local\Programs\Python\Python313\python.exe -m pip install -r requirements.txt

# Step 2: Run data cleaning, validation, EDA reports & charts (reads data/raw/retail_customer_sales_dataset.csv)
C:\Users\HP\AppData\Local\Programs\Python\Python313\python.exe python/clean_and_eda.py

# Step 3: Run advanced analytics (RFM segmentation, geo, category & YoY CSV exports + chart 05)
C:\Users\HP\AppData\Local\Programs\Python\Python313\python.exe python/advanced_analytics.py

# Step 4: Regenerate Power BI dashboard layout preview mockups in screenshots/
C:\Users\HP\AppData\Local\Programs\Python\Python313\python.exe python/generate_dashboard_mockups.py
```

### Opening & Saving Power BI Dashboard
1. Launch **Microsoft Power BI Desktop** and open `C:\Users\HP\Desktop\Hcl Project\powerbi\Hcl_Sales_Dashboard.pbip`.
2. Click **Home → Refresh** to load the latest `7,000` rows from `data/processed/retail_ecommerce_sales_cleaned.csv`.
3. Inspect **Model View** (`Dim_Date` marked as Date Table on `[Date]`, 3 active `1:*` relationships) and **Report View** (`Executive Overview` & `Profit, Customer & Channel`).
4. Click **File → Save As** and save as `C:\Users\HP\Desktop\Hcl Project\powerbi\Hcl_Sales_Dashboard.pbix`.

### Optional Git Commit & Push
```powershell
git add .
git commit -m "Update project for retail_customer_sales_dataset.csv and add procedure docs"
git remote add origin https://github.com/25VA151/HCL-Retail-Ecommerce-Sales-Analytics.git
git push -u origin main
```

---

## 19. Project Limitations and Future Scope

### Current Limitations
1. **Manual Power BI `.pbix` Save Pending:** Because headless Windows GUI automation is unavailable (`MainWindowHandle = 0`), the live `.pbix` binary must be saved manually after opening `Hcl_Sales_Dashboard.pbip`.
2. **Oracle SQL Schema Alignment Pending:** `sql/*.sql` and `python/validate_phase2_sql.py` were authored for the original 30-column dataset and need column alignment before loading `retail_customer_sales_dataset.csv` into Oracle.
3. **Unit-Price Grouping in `product_performance.csv`:** In `python/advanced_analytics.py`, `compute_product_performance()` groups by `unit_price`, which varies per transaction in `retail_customer_sales_dataset.csv`, splitting SKU rows across price points in `reports/exports/product_performance.csv` (and reporting single-row `$122,950.97` in `business_insights_and_recommendations.md` rather than SKU-level `$7,859,851.28` for `LED Monitor`).
4. **Delivery Mode Lead Times:** In the raw data, `Standard`, `Express`, and `Same-Day` all average `~5.64–5.78` delivery days, reflecting raw dataset characteristics rather than real-world courier SLAs.
5. **Jupyter Notebook & Prior Submission PDF:** `python/sales_cleaning_and_eda.ipynb` and `HCL_Submission/HCL_Retail_Ecommerce_Sales_Analytics_Project_Report.pdf` contain outputs from the initial synthetic dataset phase and have not been re-run on the new dataset.

### Future Scope
- Align `sql/01..06_*.sql` and `02_load_cleaned_data.ctl` with the `36`-column schema and execute against Oracle 23ai Free / XE.
- Remove `unit_price` from `compute_product_performance()` grouping in `advanced_analytics.py` for aggregated SKU exports.
- Add a dedicated **Payment & Returns Analysis** page in Power BI utilizing `payment_method`, `delivery_mode`, `returned`, `customer_rating`, and `satisfaction_level`.
- Parameterize `pCsvPath` in Power Query for seamless deployment across machines and Power BI Service scheduled refresh.

---

## 20. Final Conclusion

The **HCL Retail E-Commerce Sales Analytics** project establishes a complete, auditable analytics workflow from raw CSV ingestion (`7,084` rows) through Python data cleaning (`7,000` validated rows, `$76,731,189.27` revenue, `$25,127,882.66` profit), RFM customer segmentation (`1,576` customers), and a schema-validated Power BI PBIP semantic model (`4` tables, `29` DAX measures, `24` PBIR visuals). All Python outputs, cleaned datasets, mockups, and Power BI definitions are fully verified on disk, with only interactive Power BI Desktop `.pbix` saving, Oracle SQL schema sync/execution, and GitHub push of the updated dataset remaining as documented manual steps.
