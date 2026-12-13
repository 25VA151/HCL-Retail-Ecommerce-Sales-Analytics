# Data Quality Report (Phase 1)

**Source Dataset:** `data/raw/retail_ecommerce_sales_sample_raw.csv` (**Sample Data — Synthetic Retail & E-Commerce Transactions**)
**Raw Shape:** 5,150 rows x 21 columns
**Cleaned Shape:** 4,892 rows x 30 columns

## 1. Missing Values Detected & Resolution

| Raw Column | Missing Count | Resolution Strategy |
|---|---:|---|
| `Order Date` | 5 | Quarantined (unparseable/missing date strings such as 'N/A', 'TBD', '2024-02-30') |
| `Customer Name` | 86 | Imputed with `'Unknown Customer'` |
| `Region` | 66 | Imputed deterministically from `City -> Region` lookup |
| `Unit Price` | 40 | Imputed from canonical `Product ID -> Unit Price` catalog |
| `Discount` | 92 | Imputed with `0.0` (no discount) |
| `Total Sales` | 36 | Recalculated from `Unit Price * Quantity * (1 - Discount)` when inputs valid |
| `Ship Mode` | 50 | Imputed with modal shipping mode (`Standard Class`) |

## 2. Duplicates & Invalid Records Quarantined

- **Exact duplicate rows removed:** 120
- **Near-duplicate `(order_id, product_id)` rows removed:** 30
- **Total invalid rows quarantined to `data/processed/quarantined_invalid_records.csv`:** 108
  - Negative or zero `Total Sales`: 57
  - Non-positive or missing `Quantity`: 25
  - Out-of-range `Discount` (`< 0` or `>= 1`): 20
  - Invalid / unparseable `Order Date`: 18
  - Invalid / unparseable `Ship Date`: 0
  - `Ship Date < Order Date`: 0

## 3. Standardization & Enrichment Applied
- Parsed 5 mixed raw date formats (`YYYY-MM-DD`, `MM/DD/YYYY`, `YYYY/MM/DD`, `DD-Mon-YYYY`, `Mon DD, YYYY`) into ISO `YYYY-MM-DD`.
- Normalized `Region` from **27** messy variants into **5** canonical regions (`Central`, `East`, `North`, `South`, `West`).
- Normalized `Product Name` from **93** messy/typo variants into **23** canonical SKU names matching the 23 `Product ID` values 1-to-1.
- Reconciled `gross_sales`, `discount_amount`, `total_sales`, `total_cost`, `profit`, and `profit_margin_pct`.
- Added analytical calendar & SLA fields (`order_year`, `order_quarter`, `order_month`, `order_month_name`, `ship_days`).

## 4. Automated Post-Cleaning Validation Results

| Validation Check | Expected | Actual | Status |
|---|---|---|---|
| Row Count Reconciliation | 4,892 | 4,892 | **PASS** |
| Zero Missing Values | 0 nulls | 0 nulls | **PASS** |
| Zero Exact Duplicate Rows | 0 | 0 | **PASS** |
| Unique (order_id, product_id) Line Keys | 0 duplicates | 0 duplicates | **PASS** |
| All Dates Valid ISO YYYY-MM-DD & Ship >= Order | 100% valid | 4,892 / 4,892 | **PASS** |
| Positive Total Sales & Quantity | Min Sales > 0, Min Qty > 0 | Min Sales=$10.49, Min Qty=1 | **PASS** |
| Standardized Regions (5 Canonical Values) | 5 regions | 5 (Central, East, North, South, West) | **PASS** |
| 1-to-1 Product ID to Product Name Consistency | 23 IDs == 23 Names | 23 IDs, 23 Names | **PASS** |
| Total Sales Formula Reconciliation | Max diff < $0.02 | Max diff=$0.0100 | **PASS** |
| Profit Formula Reconciliation | Max diff < $0.02 | Max diff=$0.0000 | **PASS** |