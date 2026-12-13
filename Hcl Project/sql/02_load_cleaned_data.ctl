-- ============================================================================
-- File:        02_load_cleaned_data.ctl
-- Project:     Sales Performance Dashboard - Retail & E-Commerce (Phase 2)
-- Purpose:     Oracle SQL*Loader control file to bulk load Phase 1 cleaned CSV
--              (data/processed/retail_ecommerce_sales_cleaned.csv) into
--              STG_RETAIL_SALES.
--
-- Usage (run from project root "Hcl Project"):
--   sqlldr userid=retail_bi/<password>@localhost:1521/XEPDB1 ^
--          control=sql/02_load_cleaned_data.ctl ^
--          log=reports/sqlldr_retail_sales.log ^
--          bad=reports/sqlldr_retail_sales.bad
-- ============================================================================

OPTIONS (SKIP=1, ROWS=1000, ERRORS=50)
LOAD DATA
CHARACTERSET UTF8
INFILE 'data/processed/retail_ecommerce_sales_cleaned.csv'
TRUNCATE
INTO TABLE stg_retail_sales
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    order_id          CHAR(20),
    order_date        DATE "YYYY-MM-DD",
    ship_date         DATE "YYYY-MM-DD",
    order_year        INTEGER EXTERNAL,
    order_quarter     CHAR(4),
    order_month       CHAR(7),
    order_month_name  CHAR(10),
    ship_days         INTEGER EXTERNAL,
    sales_channel     CHAR(25),
    ship_mode         CHAR(25),
    customer_id       CHAR(20),
    customer_name     CHAR(100),
    segment           CHAR(25),
    city              CHAR(50),
    region            CHAR(20),
    product_id        CHAR(20),
    category          CHAR(50),
    sub_category      CHAR(50),
    product_name      CHAR(120),
    unit_price        DECIMAL EXTERNAL,
    quantity          INTEGER EXTERNAL,
    discount          DECIMAL EXTERNAL,
    gross_sales       DECIMAL EXTERNAL,
    discount_amount   DECIMAL EXTERNAL,
    total_sales       DECIMAL EXTERNAL,
    unit_cost         DECIMAL EXTERNAL,
    total_cost        DECIMAL EXTERNAL,
    profit            DECIMAL EXTERNAL,
    profit_margin_pct DECIMAL EXTERNAL,
    data_source       CHAR(40)
)
