-- ============================================================================
-- File:        run_all_oracle.sql
-- Project:     Sales Performance Dashboard - Retail & E-Commerce (Phase 2)
-- Purpose:     Master SQL*Plus / SQLcl script to run DDL, ETL, Analysis, and
--              Power BI Views in order (after SQL*Loader populates staging).
--
-- Prerequisites:
--   1. Connect via SQL*Plus or SQLcl from the project root ("Hcl Project"):
--        sqlplus retail_bi/<password>@localhost:1521/XEPDB1
--   2. Run DDL first:
--        @sql/01_schema_ddl.sql
--   3. Exit or open a second terminal and bulk load CSV via SQL*Loader:
--        sqlldr userid=retail_bi/<password>@localhost:1521/XEPDB1 ^
--               control=sql/02_load_cleaned_data.ctl ^
--               log=reports/sqlldr_retail_sales.log
--   4. Run ETL, Demos, Business Queries & Power BI Views:
--        @sql/03_etl_populate_tables.sql
--        @sql/04_sql_feature_demos.sql
--        @sql/05_business_analysis_queries.sql
--        @sql/06_powerbi_views.sql
-- ============================================================================

SET ECHO ON
SET PAGESIZE 100
SET LINESIZE 200
SET FEEDBACK ON

PROMPT === Step 1: Populating Normalized 3NF Tables (CUSTOMERS, PRODUCTS, ORDERS, SALES) ===
@sql/03_etl_populate_tables.sql

PROMPT === Step 2: Creating Power BI Analytical Views ===
@sql/06_powerbi_views.sql

PROMPT === Step 3: Executing SQL Feature Demonstrations ===
@sql/04_sql_feature_demos.sql

PROMPT === Step 4: Executing Business Analysis KPI Queries ===
@sql/05_business_analysis_queries.sql

PROMPT === Phase 2 Oracle SQL Execution Complete ===
