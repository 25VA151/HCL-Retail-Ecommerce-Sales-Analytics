# Data Dictionary — Phase 1 (Retail & E-Commerce Sales)

> **Dataset Notice:** `retail_ecommerce_sales_sample_raw.csv` is a synthetic sample dataset (`SAMPLE_DATA_SYNTHETIC`) generated via `python/generate_sample_data.py` because Kaggle API credentials were unavailable.

## Cleaned Dataset Schema (`data/processed/retail_ecommerce_sales_cleaned.csv`)

| Column Name | Data Type | Description | Example |
|---|---|---|---|
| `order_id` | String | Unique order identifier (`ORD-YYYY-NNNNNN`) | `ORD-2023-100001` |
| `order_date` | Date (`YYYY-MM-DD`) | Standardized order placement date | `2023-01-01` |
| `ship_date` | Date (`YYYY-MM-DD`) | Standardized shipment date (`>= order_date`) | `2023-01-05` |
| `order_year` | Integer | Calendar year extracted from `order_date` | `2023` |
| `order_quarter` | String | Calendar quarter (`Q1`–`Q4`) | `Q1` |
| `order_month` | String (`YYYY-MM`) | Year-month key for time-series aggregation | `2023-01` |
| `order_month_name` | String | Abbreviated month name (`Jan`–`Dec`) | `Jan` |
| `ship_days` | Integer | Fulfillment lead time in days (`ship_date - order_date`) | `4` |
| `sales_channel` | String | Sales channel (`E-Commerce`, `Retail Store`) | `E-Commerce` |
| `ship_mode` | String | Shipping tier (`Standard Class`, `Second Class`, `First Class`, `Same Day`) | `Standard Class` |
| `customer_id` | String | Unique customer identifier (`CUST-NNNN`) | `CUST-1042` |
| `customer_name` | String | Customer full name (`Unknown Customer` if missing in raw) | `Aarav Sharma` |
| `segment` | String | Customer segment (`Consumer`, `Corporate`, `Home Office`) | `Consumer` |
| `city` | String | Customer city | `Seattle` |
| `region` | String | Standardized region (`Central`, `East`, `North`, `South`, `West`) | `West` |
| `product_id` | String | Unique SKU identifier (`PRD-NNNN`) | `PRD-1007` |
| `category` | String | Standardized product category | `Technology` |
| `sub_category` | String | Standardized product sub-category | `Computing` |
| `product_name` | String | Standardized canonical product name | `15-Inch Business Laptop` |
| `unit_price` | Float (2 dp) | List unit price ($) | `899.00` |
| `quantity` | Integer (`>= 1`) | Units ordered on line item | `2` |
| `discount` | Float (`0.00`–`0.30`) | Promotional discount fraction | `0.10` |
| `gross_sales` | Float (2 dp) | `unit_price * quantity` ($) | `1798.00` |
| `discount_amount` | Float (2 dp) | `gross_sales * discount` ($) | `179.80` |
| `total_sales` | Float (2 dp) | Net revenue: `gross_sales * (1 - discount)` ($) | `1618.20` |
| `unit_cost` | Float (2 dp) | Unit COGS ($) | `620.00` |
| `total_cost` | Float (2 dp) | Line COGS: `unit_cost * quantity` ($) | `1240.00` |
| `profit` | Float (2 dp) | Net line profit: `total_sales - total_cost` ($) | `378.20` |
| `profit_margin_pct` | Float (2 dp) | `(profit / total_sales) * 100` (%) | `23.37` |
| `data_source` | String | Provenance marker (`SAMPLE_DATA_SYNTHETIC`) | `SAMPLE_DATA_SYNTHETIC` |
