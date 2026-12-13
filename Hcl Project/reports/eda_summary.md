# Exploratory Data Analysis (EDA) Summary

- **Date Coverage:** 2023-01-01 to 2025-12-31
- **Cleaned Line Items:** 4,892
- **Unique Orders:** 4,049
- **Total Units Sold:** 22,035
- **Total Revenue (Net Sales):** $3,182,082.67
- **Total Cost:** $1,911,240.40
- **Total Profit:** $1,270,842.27
- **Overall Profit Margin:** 39.94%
- **Average Order Value (AOV):** $785.89

## Performance by Category

| Category | Orders | Units | Total Sales ($) | Total Profit ($) | Margin % |
|---|---:|---:|---:|---:|---:|
| Technology | 1,565 | 7,564 | $1,517,652.44 | $544,813.44 | 35.90% |
| Furniture | 1,219 | 5,801 | $1,221,002.20 | $503,188.20 | 41.21% |
| Apparel & Lifestyle | 817 | 3,849 | $252,168.57 | $130,696.97 | 51.83% |
| Office Supplies | 1,050 | 4,821 | $191,259.46 | $92,143.66 | 48.18% |

## Performance by Region

| Region | Orders | Total Sales ($) | Total Profit ($) | Margin % |
|---|---:|---:|---:|---:|
| South | 1,003 | $879,169.93 | $345,522.33 | 39.30% |
| West | 997 | $739,299.48 | $298,898.08 | 40.43% |
| Central | 741 | $593,534.34 | $237,554.24 | 40.02% |
| East | 800 | $571,084.67 | $231,415.57 | 40.52% |
| North | 508 | $398,994.25 | $157,452.05 | 39.46% |

## Performance by Sales Channel

| Sales Channel | Orders | Total Sales ($) | Total Profit ($) |
|---|---:|---:|---:|
| E-Commerce | 2,306 | $1,756,364.06 | $705,353.56 |
| Retail Store | 1,743 | $1,425,718.61 | $565,488.71 |

## Top 5 Products by Total Sales

| Product ID | Product Name | Category | Units | Total Sales ($) | Total Profit ($) |
|---|---|---|---:|---:|---:|
| PRD-1007 | 15-Inch Business Laptop | Technology | 855 | $718,390.90 | $188,290.90 |
| PRD-2002 | Executive Leather Chair | Furniture | 963 | $351,636.55 | $134,961.55 |
| PRD-1006 | 27-Inch 4K Monitor | Technology | 1,014 | $332,422.50 | $114,412.50 |
| PRD-2004 | L-Shaped Study Desk | Furniture | 1,103 | $331,409.10 | $127,354.10 |
| PRD-2001 | Mesh Ergonomic Office Chair | Furniture | 946 | $229,474.00 | $95,142.00 |

## Visualizations
- `reports/01_data_cleaning_comparison.png`
- `reports/02_eda_revenue_profit_by_category_region.png`
- `reports/03_eda_monthly_sales_profit_trend.png`
- `reports/04_eda_channel_segment_top_products.png`