# Project Architecture & End-to-End Pipeline

## 1. End-to-End Data Flow

```text
[1. Raw Data Layer]
  data/raw/retail_ecommerce_sales_sample_raw.csv (5,150 rows x 21 cols)
         │
         ▼  python/clean_and_eda.py
[2. Cleaning, Deduplication & Quarantine]
  ├── data/processed/quarantined_invalid_records.csv (108 invalid/negative rows)
  └── data/processed/retail_ecommerce_sales_cleaned.csv (4,892 rows x 30 cols)
         │
         ├──► [2A. Advanced Python Analytics] python/advanced_analytics.py
         │      └── reports/exports/*.csv (7 analytical summary tables)
         │      └── reports/business_insights_and_recommendations.md
         │
         ├──► [3. Oracle SQL 3NF Warehouse] sql/01..06 + run_all_oracle.sql
         │      ├── STG_RETAIL_SALES (4,892)
         │      ├── CUSTOMERS (650) ──┐
         │      ├── PRODUCTS (23)     ──┼──► ORDERS (4,049) ──► SALES (4,892)
         │      └── VW_PBI_* (6 Power BI Analytical Views)
         │
         └──► [4. Power BI Semantic Model & Report] powerbi/Hcl_Sales_Dashboard.pbip
                ├── Fact_Sales (30 columns, Import M partition)
                ├── Dim_Customers (650 rows)
                ├── Dim_Products (23 SKUs + Product Hierarchy)
                ├── Dim_Date (Time/Date Table + Calendar Hierarchy)
                ├── _Measures (29 DAX measures)
                └── Report (PBIR + dashboard_theme.json)
```

## 2. Star Schema Relationships (Power BI & Oracle SQL)

- `Dim_Date[Date]` (`1`) $\rightarrow$ `Fact_Sales[order_date]` (`*`)
- `Dim_Customers[customer_id]` (`1`) $\rightarrow$ `Fact_Sales[customer_id]` (`*`)
- `Dim_Products[product_id]` (`1`) $\rightarrow$ `Fact_Sales[product_id]` (`*`)
