# Oracle Database Setup & Execution Guide (Phase 2)

This guide explains how to set up the Oracle Database schema, load the Phase 1 cleaned CSV (`data/processed/retail_ecommerce_sales_cleaned.csv`), run the analytical queries, and expose the Power BI views.

> **Environment Note:** No local Oracle Database service or `sqlplus` / `sqlldr` client is installed in the current execution environment. Follow the manual setup steps below on any machine with Oracle Database 19c, 21c, 23ai Free, or Oracle XE.

---

## 1. Prerequisites (Manual Setup)

1. **Oracle Database** (one of the following):
   - **Oracle Database Free / XE on Windows** (default pluggable database `XEPDB1` or `FREEPDB1` on port `1521`)
   - **Oracle Container Image** (e.g., `container-registry.oracle.com/database/free:latest`)
   - **Oracle Instant Client / SQL*Plus / SQL*Loader** on `PATH` (or **Oracle SQL Developer** / **SQLcl**).
2. **Create a Dedicated Analytics Schema/User** (run as `SYSTEM` or `SYSDBA`):

```sql
-- Connect to PDB first (e.g., XEPDB1 or FREEPDB1)
ALTER SESSION SET CONTAINER = XEPDB1;

CREATE USER retail_bi IDENTIFIED BY "YourStrongPassword123"
    DEFAULT TABLESPACE users
    TEMPORARY TABLESPACE temp
    QUOTA UNLIMITED ON users;

GRANT CREATE SESSION, CREATE TABLE, CREATE VIEW, CREATE SEQUENCE TO retail_bi;
```

---

## 2. Schema Architecture (3NF + Staging)

- **`STG_RETAIL_SALES`**: 30-column staging table matching `data/processed/retail_ecommerce_sales_cleaned.csv`.
- **`CUSTOMERS`** (`PK: customer_id`): `650` unique customers (`customer_name`, `segment`).
- **`PRODUCTS`** (`PK: product_id`, `UQ: product_name`): `23` unique SKUs (`category`, `sub_category`, `unit_price`, `unit_cost`).
- **`ORDERS`** (`PK: order_id`, `FK: customer_id -> CUSTOMERS`): `4,049` unique orders (`order_date`, `ship_date`, calendar attributes, `sales_channel`, `ship_mode`, `city`, `region`).
- **`SALES`** (`PK: sale_id` identity, `FK: order_id -> ORDERS`, `FK: product_id -> PRODUCTS`, `UQ: (order_id, product_id)`): `4,892` order line items (`quantity`, `discount`, `gross_sales`, `discount_amount`, `total_sales`, `total_cost`, `profit`, `profit_margin_pct`).

---

## 3. Step-by-Step Execution

Run all commands from the project root (`Hcl Project`):

### Step A: Create Tables, Constraints, and Indexes
```powershell
sqlplus retail_bi/YourStrongPassword123@localhost:1521/XEPDB1 @sql/01_schema_ddl.sql
```

### Step B: Import Cleaned CSV into `STG_RETAIL_SALES`

**Option 1 — Oracle SQL*Loader (Recommended for bulk loads):**
```powershell
sqlldr userid=retail_bi/YourStrongPassword123@localhost:1521/XEPDB1 `
       control=sql/02_load_cleaned_data.ctl `
       log=reports/sqlldr_retail_sales.log `
       bad=reports/sqlldr_retail_sales.bad
```

**Option 2 — Pure Python `oracledb` Thin Mode (no `sqlldr` needed):**
```powershell
python -m pip install oracledb
python python/oracle_csv_loader.py --user retail_bi --password YourStrongPassword123 --dsn localhost:1521/XEPDB1
```

### Step C: Populate 3NF Tables, Create Power BI Views, and Run Queries
```powershell
sqlplus retail_bi/YourStrongPassword123@localhost:1521/XEPDB1 @sql/run_all_oracle.sql
```
*(Or execute `03_etl_populate_tables.sql`, `06_powerbi_views.sql`, `04_sql_feature_demos.sql`, and `05_business_analysis_queries.sql` individually in Oracle SQL Developer.)*

---

## 4. Power BI Views Ready for Phase 3

- `VW_PBI_SALES_FACT_DETAIL` — Star-joined detail view across all 4 tables
- `VW_PBI_MONTHLY_PERFORMANCE` — Monthly KPIs, MoM growth %, and YTD cumulative sales
- `VW_PBI_CATEGORY_REGION_SUMMARY` — Revenue/profit matrix by year, channel, region, category, sub-category
- `VW_PBI_PRODUCT_PERFORMANCE` — SKU rankings, units, discount %, and profit margins
- `VW_PBI_CUSTOMER_SUMMARY` — Customer lifetime spend, orders, recency, and value tier
- `VW_PBI_YOY_GROWTH` — Annual Year-over-Year sales & profit growth scorecard

---

## 5. Local Relational & Syntax Validation (Without Live Oracle)

To verify SQL syntax, PK/FK/CHECK integrity, ETL row counts, and KPI reconciliation locally without an Oracle server:
```powershell
python python/validate_phase2_sql.py
```
See [phase2_sql_validation_report.md](../reports/phase2_sql_validation_report.md) for full validation outputs.
