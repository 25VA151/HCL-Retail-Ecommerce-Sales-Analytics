# Before-and-After Data Cleaning Summary

> **Dataset Notice:** Generated from synthetic sample data (`data/raw/retail_ecommerce_sales_sample_raw.csv`, clearly identified as `SAMPLE_DATA_SYNTHETIC`) because Kaggle API credentials were unavailable.

## Key Metrics Comparison

| Metric | Before Cleaning | After Cleaning | Delta |
|---|---:|---:|---:|
| Row Count | 5,150 | 4,892 | -258 |
| Column Count | 21 | 30 | +9 |
| Total Missing Cells | 375 | 0 | -375 |
| Exact Duplicate Rows | 120 | 0 | -120 |
| Duplicate (Order ID, Product ID) Keys | 150 | 0 | -150 |
| Negative Sales Rows | 46 | 0 | -46 |
| Zero Sales Rows | 12 | 0 | -12 |
| Invalid Quantity Rows (<= 0) | 27 | 0 | -27 |
| Invalid Discount Rows (<0 or >=1) | 21 | 0 | -21 |
| Invalid/Unparseable Order Dates | 18 | 0 | -18 |
| Distinct Region Labels | 27 | 5 | -22 |
| Distinct Product Names | 93 | 23 | -70 |
| Total Sales ($) | $3,266,168.15 | $3,182,082.67 | $-84,085.48 |
| Total Profit ($) | $1,336,343.03 | $1,270,842.27 | $-65,500.76 |

## Row Reconciliation
- **Raw input rows:** 5,150
- **Exact duplicates removed:** -120
- **Near-duplicate (Order ID, Product ID) rows removed:** -30
- **Invalid/negative/unparseable rows quarantined:** -108
- **Final cleaned rows:** **4,892**

![Before vs After Cleaning Comparison](01_data_cleaning_comparison.png)