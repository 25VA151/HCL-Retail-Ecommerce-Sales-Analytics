# Phase 2: Oracle SQL Schema & Query Validation Report

## 1. Oracle Environment & Connectivity Check

| Component | Status | Notes |
|---|---|---|
| `sqlplus` | Not installed | Manual Oracle DB / Client installation required for live execution |
| `sqlldr` | Not installed | Required only for SQL*Loader CLI bulk load (Python `oracledb` alternative provided) |
| `sql` (SQLcl) | Not installed | Optional modern Oracle CLI |
| Python `oracledb` | Not installed | Optional thin-mode Python loader (`python/oracle_csv_loader.py`) |

> **Validation Scope:** Because no local Oracle Database instance is installed in this environment, live Oracle execution was not run. Instead, all `.sql` / `.ctl` artifacts underwent static syntax & cross-reference verification, and the full 3NF schema (`CUSTOMERS`, `PRODUCTS`, `ORDERS`, `SALES`), PK/FK/CHECK constraints, ETL logic, and analytical queries were executed and reconciled in-memory via Python `sqlite3` against `data/processed/retail_ecommerce_sales_cleaned.csv`.

## 2. SQL Artifact Static Verification

| Script | Lines | Parentheses Balanced | Quotes Balanced | Status |
|---|---:|---|---|---|
| `sql/01_schema_ddl.sql` | 198 | True | True | **PASS** |
| `sql/02_load_cleaned_data.ctl` | 54 | True | True | **PASS** |
| `sql/03_etl_populate_tables.sql` | 184 | True | True | **PASS** |
| `sql/04_sql_feature_demos.sql` | 252 | True | True | **PASS** |
| `sql/05_business_analysis_queries.sql` | 240 | True | True | **PASS** |
| `sql/06_powerbi_views.sql` | 223 | True | True | **PASS** |
| `sql/run_all_oracle.sql` | 40 | True | True | **PASS** |

## 3. Relational 3NF Normalization & Constraint Verification

| Normalized Table | Primary Key | Foreign Keys | Loaded Row Count | Constraint Status |
|---|---|---|---:|---|
| `STG_RETAIL_SALES` | *(Staging)* | None | 4,892 | **PASS** |
| `CUSTOMERS` | `customer_id` | None | 650 | **PASS** |
| `PRODUCTS` | `product_id` | None | 23 | **PASS** |
| `ORDERS` | `order_id` | `customer_id -> CUSTOMERS` | 4,049 | **PASS** |
| `SALES` | `sale_id` (Identity) | `order_id -> ORDERS`, `product_id -> PRODUCTS` | 4,892 | **PASS** |

## 4. Reconciled Business KPIs (Simulated Relational Query Results)

- **Total Orders:** 4,049
- **Total Sales Line Items:** 4,892
- **Total Units Sold:** 22,035
- **Total Sales ($):** $3,182,082.67 *(matches Phase 1 cleaned CSV exactly)*
- **Total Cost ($):** $1,911,240.40
- **Total Profit ($):** $1,270,842.27 *(matches Phase 1 cleaned CSV exactly)*
- **Overall Profit Margin:** 39.94%

### Year-over-Year (YoY) Sales Growth

| Order Year | Orders | Annual Sales ($) | Prev Year Sales ($) | YoY Growth % | Annual Profit ($) |
|---:|---:|---:|---:|---:|---:|
| 2023 | 1,373 | $1,078,275.43 | N/A | N/A | $433,264.63 |
| 2024 | 1,310 | $1,022,173.71 | $1,078,275.43 | -5.20% | $409,241.21 |
| 2025 | 1,366 | $1,081,633.53 | $1,022,173.71 | +5.82% | $428,336.43 |

### Top 10 Products by Total Sales

| Product ID | Product Name | Category | Units Sold | Total Sales ($) | Total Profit ($) |
|---|---|---|---:|---:|---:|
| PRD-1007 | 15-Inch Business Laptop | Technology | 855 | $718,390.90 | $188,290.90 |
| PRD-2002 | Executive Leather Chair | Furniture | 963 | $351,636.55 | $134,961.55 |
| PRD-1006 | 27-Inch 4K Monitor | Technology | 1,014 | $332,422.50 | $114,412.50 |
| PRD-2004 | L-Shaped Study Desk | Furniture | 1,103 | $331,409.10 | $127,354.10 |
| PRD-2001 | Mesh Ergonomic Office Chair | Furniture | 946 | $229,474.00 | $95,142.00 |
| PRD-1004 | Noise Cancelling Headphones | Technology | 1,054 | $195,150.16 | $91,858.16 |
| PRD-2003 | Standing Desk Converter | Furniture | 939 | $157,027.75 | $70,639.75 |
| PRD-4004 | Carry-On Hardside Spinner | Apparel & Lifestyle | 1,011 | $140,991.25 | $66,177.25 |
| PRD-2005 | 4-Tier Steel Bookshelf | Furniture | 946 | $113,984.40 | $53,440.40 |
| PRD-3004 | Cross-Cut Paper Shredder | Office Supplies | 916 | $98,905.75 | $42,113.75 |

### Top 10 Customers by Total Spend

| Customer ID | Customer Name | Segment | Orders | Total Spend ($) | Total Profit ($) |
|---|---|---|---:|---:|---:|
| CUST-1485 | Emma Davis | Consumer | 9 | $19,326.18 | $7,407.18 |
| CUST-1626 | Sophia Nair | Consumer | 10 | $17,959.19 | $5,444.09 |
| CUST-1100 | Mia Lewis | Consumer | 7 | $15,885.39 | $5,721.39 |
| CUST-1073 | Aarav Brown | Home Office | 7 | $15,296.50 | $5,382.00 |
| CUST-1455 | Chloe Williams | Corporate | 10 | $14,878.47 | $5,139.17 |
| CUST-1436 | Liam Johnson | Corporate | 9 | $14,641.88 | $5,193.78 |
| CUST-1586 | Mia Williams | Consumer | 9 | $14,581.47 | $4,129.47 |
| CUST-1063 | Sophia Nair | Home Office | 7 | $14,422.07 | $4,715.07 |
| CUST-1515 | Ava Williams | Home Office | 7 | $14,364.40 | $5,348.10 |
| CUST-1155 | Ananya Thomas | Consumer | 9 | $13,635.56 | $3,405.66 |