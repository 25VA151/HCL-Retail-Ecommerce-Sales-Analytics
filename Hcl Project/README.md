# HCL Retail & E-Commerce Sales Analytics Project

End-to-end Retail & E-Commerce Sales Analytics solution combining **Python (Pandas, NumPy, Matplotlib, Seaborn, Jupyter)**, **Oracle SQL (3NF Warehouse & Views)**, and **Microsoft Power BI (PBIP / TMDL / DAX / Power Query M)**.

> **Honest Deliverable Status:**
> - **Python Cleaning, Validation, EDA & Advanced Analytics:** **100% Complete & Executed** (all scripts verified end-to-end).
> - **Oracle SQL 3NF Schema, Queries & Views:** **100% Prepared & Locally Verified** (`sqlplus`/`sqlldr` are not installed on this host; verified locally via SQLite 3NF simulation).
> - **Power BI (`powerbi/Hcl_Sales_Dashboard.pbip`):** **PBIP + TMDL Semantic Model + PBIR Report + DAX + Theme Complete.** Because this agent shell runs in a non-interactive Window Station (`MainWindowHandle = 0`), Power BI Desktop GUI automation could not save a binary `.pbix`. No fake `.pbix` was created—open `powerbi/Hcl_Sales_Dashboard.pbip` in Power BI Desktop and save as `powerbi/Hcl_Sales_Dashboard.pbix`.
> - **Dataset Note:** Kaggle CLI/credentials (`kaggle.json`) were unavailable, so [`python/generate_sample_data.py`](python/generate_sample_data.py) generates a clearly labeled synthetic sample dataset (`SAMPLE_DATA_SYNTHETIC`, seed `42`).

---

## 1. Problem Statement & Project Objectives

### Problem Statement
Retail and E-Commerce operations generate multi-channel transactional records across regions, product categories, and customer segments that often suffer from duplicate entries, missing attributes, mixed date formats, inconsistent region/product naming, and negative or invalid amounts—preventing reliable KPI reporting and margin analysis.

### Objectives
1. Build an automated, reproducible Python ETL pipeline that cleans, standardizes, validates, and quarantines invalid records while preserving raw data.
2. Perform Exploratory Data Analysis (EDA), RFM customer segmentation, product/category profitability analysis, geographic analysis, and YoY trend modeling.
3. Design a normalized 3NF Oracle SQL warehouse (`CUSTOMERS`, `PRODUCTS`, `ORDERS`, `SALES`) and Power BI-ready analytical views (`VW_PBI_*`).
4. Deliver a refreshable Power BI Semantic Model & Report (`Hcl_Sales_Dashboard.pbip`) with a dynamic `Dim_Date` table, star-schema relationships, 29 DAX measures, and a custom corporate theme.

---

## 2. Dataset Description

- **Raw Dataset:** `data/raw/retail_ecommerce_sales_sample_raw.csv` (`5,150` rows × `21` columns, labeled `SAMPLE_DATA_SYNTHETIC`)
- **Cleaned Dataset:** `data/processed/retail_ecommerce_sales_cleaned.csv` (`4,892` rows × `30` columns, `0` nulls, `0` duplicates)
- **Quarantined Records:** `data/processed/quarantined_invalid_records.csv` (`108` rows with negative/zero sales, invalid quantities, out-of-range discounts, or unparseable dates)
- **Date Coverage:** `2023-01-01` to `2025-12-31` across `4,049` unique orders, `650` customers, `23` SKUs, `4` categories, `5` regions, `16` cities, and `2` channels (`E-Commerce`, `Retail Store`).
- See [`documentation/data_dictionary.md`](documentation/data_dictionary.md) for all 30 column definitions.

---

## 3. Technology Stack

- **Python 3.13:** `pandas`, `numpy`, `matplotlib`, `seaborn`, `jupyter`, `nbformat`, `nbconvert`, `sqlite3`
- **Oracle SQL:** DDL, SQL*Loader (`.ctl`), `MERGE` ETL, Window & Aggregate queries, Analytical Views (`VW_PBI_*`)
- **Power BI:** Power BI Project (`.pbip`), TMDL Semantic Model, PBIR Report, Power Query M, DAX, JSON Theme
- **Version Control:** Git + Git LFS + `.gitignore`

---

## 4. Project Structure & Architecture

See [`documentation/project_architecture.md`](documentation/project_architecture.md) for the end-to-end data flow diagram.

```text
Hcl Project/
├── data/
│   ├── raw/retail_ecommerce_sales_sample_raw.csv
│   └── processed/
│       ├── retail_ecommerce_sales_cleaned.csv
│       └── quarantined_invalid_records.csv
├── python/
│   ├── generate_sample_data.py
│   ├── clean_and_eda.py
│   ├── advanced_analytics.py
│   ├── oracle_csv_loader.py
│   ├── validate_phase2_sql.py
│   ├── generate_dashboard_mockups.py
│   └── sales_cleaning_and_eda.ipynb
├── sql/
│   ├── 01_schema_ddl.sql
│   ├── 02_load_cleaned_data.ctl
│   ├── 03_etl_populate_tables.sql
│   ├── 04_sql_feature_demos.sql
│   ├── 05_business_analysis_queries.sql
│   ├── 06_powerbi_views.sql
│   └── run_all_oracle.sql
├── powerbi/
│   ├── Hcl_Sales_Dashboard.pbip
│   ├── Hcl_Sales_Dashboard.SemanticModel/
│   ├── Hcl_Sales_Dashboard.Report/
│   ├── power_query_m_scripts.pq
│   ├── dax_measures.dax
│   ├── dashboard_theme.json
│   └── powerbi_dashboard_blueprint.md
├── reports/
│   ├── exports/                                        # 7 analytical CSV exports
│   ├── data_quality_report.md
│   ├── before_after_cleaning_summary.md / .csv
│   ├── eda_summary.md
│   ├── business_insights_and_recommendations.md
│   ├── phase2_sql_validation_report.md
│   ├── FINAL_PROJECT_VALIDATION_REPORT.md
│   └── 01..05_*.png                                    # Cleaning, EDA & Segmentation charts
├── documentation/
│   ├── data_dictionary.md
│   ├── oracle_setup_guide.md
│   └── project_architecture.md
├── screenshots/
│   ├── 01_executive_dashboard_mockup.png
│   └── 02_profit_and_channel_analysis_mockup.png
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 5. Data Cleaning Methodology

1. **Deduplication:** Removed `120` exact duplicate rows and `30` near-duplicate `(order_id, product_id)` rows.
2. **Quarantine Audit Trail:** Isolated `108` unrecoverable records (negative/zero sales, `quantity <= 0`, `discount < 0` or `>= 1`, unparseable dates) into `data/processed/quarantined_invalid_records.csv`.
3. **Standardization:** Unified 5 mixed date formats into ISO `YYYY-MM-DD`, mapped `27` messy region labels into `5` canonical regions (`Central`, `East`, `North`, `South`, `West`), and normalized `93` messy/typo product names into `23` canonical SKUs.
4. **Imputation & Financial Reconciliation:** Deterministically imputed `region` via `City -> Region`, `unit_price` via SKU catalog, `customer_name` (`Unknown Customer`), `ship_mode` (mode), and `discount` (`0.0`); recalculated `gross_sales`, `discount_amount`, `total_sales`, `total_cost`, `profit`, and `profit_margin_pct`.

---

## 6. Key Business Insights & Recommendations

- **Headline KPIs:** Net Revenue **`$3,182,082.67`** | Net Profit **`$1,270,842.27`** | Profit Margin **`39.94%`** | Orders **`4,049`** | Customers **`650`** | Units **`22,035`** | AOV **`$785.89`**.
- **Category & Margin Dynamics:** **Technology** (`$1,517,652.44`, `35.90%` margin) and **Furniture** (`$1,221,002.20`, `41.21%` margin) generate `86.1%` of revenue, whereas **Apparel & Lifestyle** (`51.83%`) and **Office Supplies** (`48.18%`) lead in percentage margin.
- **YoY Trend & Seasonality:** Revenue dipped `-5.20%` in 2024 (`$1,022,173.71`) and rebounded `+5.82%` in 2025 (`$1,081,633.53`), with recurring Q4 (Nov–Dec) spikes.
- **Customer RFM Segmentation:** `115` Platinum (`$1.22M`) and `224` Gold (`$1.26M`) accounts generate **78.0%** of total revenue.
- **Top Region & City:** **South** (`$879,169.93`, `27.63%` share) leads regionally; **Austin** (`$238,590.41`) and **Miami** (`$230,782.00`) lead all cities.
- **Recommendations:** Bundle high-margin accessories (`54.5%`) & peripherals (`58.1%`) with `Computing` (`28.8%`); focus loyalty retention on Platinum/Gold cohorts; grow North region (`Detroit`, `Cleveland`) E-Commerce penetration; pre-stock top 10 SKUs ahead of Q4.

---

## 7. Power BI Dashboard & Mockup Previews

- **Open Ready-to-Use Project:** Double-click [`powerbi/Hcl_Sales_Dashboard.pbip`](powerbi/Hcl_Sales_Dashboard.pbip) in Power BI Desktop (`Fact_Sales`, `Dim_Customers`, `Dim_Products`, `Dim_Date`, `_Measures`, relationships, and `dashboard_theme.json` are pre-configured). Build visuals per [`powerbi/powerbi_dashboard_blueprint.md`](powerbi/powerbi_dashboard_blueprint.md) and save as `powerbi/Hcl_Sales_Dashboard.pbix`.
- **Dashboard Preview Mockups:**
  - [`screenshots/01_executive_dashboard_mockup.png`](screenshots/01_executive_dashboard_mockup.png)
  - [`screenshots/02_profit_and_channel_analysis_mockup.png`](screenshots/02_profit_and_channel_analysis_mockup.png)

---

## 8. Installation & Execution Instructions

```powershell
# 1. Install Python dependencies
python -m pip install -r requirements.txt

# 2. Run Phase 1 & Phase 2 Python pipelines
python python/generate_sample_data.py
python python/clean_and_eda.py
python python/advanced_analytics.py
python python/validate_phase2_sql.py
python python/generate_dashboard_mockups.py

# 3. Execute Jupyter Notebook end-to-end
python -m jupyter nbconvert --to notebook --execute --inplace python/sales_cleaning_and_eda.ipynb
```

For Oracle Database setup (`sql/01_schema_ddl.sql`, `sqlldr`, `sql/run_all_oracle.sql`), see [`documentation/oracle_setup_guide.md`](documentation/oracle_setup_guide.md).
