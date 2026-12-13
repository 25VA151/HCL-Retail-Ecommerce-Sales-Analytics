-- ============================================================================
-- File:        05_business_analysis_queries.sql
-- Project:     Sales Performance Dashboard - Retail & E-Commerce (Phase 2)
-- Purpose:     Core executive business KPI queries answering Phase 2 analytics
--              questions for Retail & E-Commerce performance (2023-2025):
--                1. Total Sales
--                2. Total Profit
--                3. Monthly Sales
--                4. Category-wise Sales
--                5. Region-wise Sales
--                6. Top 10 Products
--                7. Top Customers
--                8. Year-over-Year (YoY) Sales Growth
-- ============================================================================

-- ----------------------------------------------------------------------------
-- KPI 1 & 2: Overall Total Sales, Total Cost, Total Profit & Profit Margin
-- ----------------------------------------------------------------------------
SELECT
    COUNT(DISTINCT o.order_id)                           AS total_orders,
    COUNT(*)                                             AS total_line_items,
    SUM(s.quantity)                                      AS total_units_sold,
    ROUND(SUM(s.gross_sales), 2)                         AS gross_sales_usd,
    ROUND(SUM(s.discount_amount), 2)                     AS total_discounts_usd,
    ROUND(SUM(s.total_sales), 2)                         AS total_sales_usd,
    ROUND(SUM(s.total_cost), 2)                          AS total_cost_usd,
    ROUND(SUM(s.profit), 2)                              AS total_profit_usd,
    ROUND((SUM(s.profit) / SUM(s.total_sales)) * 100, 2) AS overall_profit_margin_pct,
    ROUND(SUM(s.total_sales) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value_usd
FROM sales s
INNER JOIN orders o ON s.order_id = o.order_id;

-- Total Sales & Total Profit split by Sales Channel (E-Commerce vs Retail Store)
SELECT
    o.sales_channel,
    COUNT(DISTINCT o.order_id)                           AS total_orders,
    ROUND(SUM(s.total_sales), 2)                         AS total_sales_usd,
    ROUND(SUM(s.profit), 2)                              AS total_profit_usd,
    ROUND((SUM(s.profit) / SUM(s.total_sales)) * 100, 2) AS profit_margin_pct,
    ROUND(
        SUM(s.total_sales) * 100.0 / SUM(SUM(s.total_sales)) OVER (),
        2
    )                                                    AS revenue_share_pct
FROM sales s
INNER JOIN orders o ON s.order_id = o.order_id
GROUP BY o.sales_channel
ORDER BY total_sales_usd DESC;

-- ----------------------------------------------------------------------------
-- KPI 3: Monthly Sales & Profit Trend (with Running Total)
-- ----------------------------------------------------------------------------
WITH monthly_agg AS (
    SELECT
        o.order_year,
        o.order_month,
        o.order_month_name,
        COUNT(DISTINCT o.order_id)   AS total_orders,
        SUM(s.quantity)              AS units_sold,
        ROUND(SUM(s.total_sales), 2) AS monthly_sales_usd,
        ROUND(SUM(s.profit), 2)      AS monthly_profit_usd
    FROM sales s
    INNER JOIN orders o ON s.order_id = o.order_id
    GROUP BY o.order_year, o.order_month, o.order_month_name
)
SELECT
    order_year,
    order_month,
    order_month_name,
    total_orders,
    units_sold,
    monthly_sales_usd,
    monthly_profit_usd,
    ROUND((monthly_profit_usd / monthly_sales_usd) * 100, 2) AS profit_margin_pct,
    ROUND(
        SUM(monthly_sales_usd) OVER (
            PARTITION BY order_year
            ORDER BY order_month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ),
        2
    ) AS ytd_sales_usd
FROM monthly_agg
ORDER BY order_month;

-- ----------------------------------------------------------------------------
-- KPI 4: Category-wise (and Sub-Category) Sales & Profit Performance
-- ----------------------------------------------------------------------------
SELECT
    p.category,
    COUNT(DISTINCT o.order_id)                           AS total_orders,
    SUM(s.quantity)                                      AS units_sold,
    ROUND(SUM(s.total_sales), 2)                         AS total_sales_usd,
    ROUND(SUM(s.profit), 2)                              AS total_profit_usd,
    ROUND((SUM(s.profit) / SUM(s.total_sales)) * 100, 2) AS profit_margin_pct,
    ROUND(
        SUM(s.total_sales) * 100.0 / SUM(SUM(s.total_sales)) OVER (),
        2
    )                                                    AS sales_share_pct
FROM sales s
INNER JOIN orders o   ON s.order_id = o.order_id
INNER JOIN products p ON s.product_id = p.product_id
GROUP BY p.category
ORDER BY total_sales_usd DESC;

SELECT
    p.category,
    p.sub_category,
    SUM(s.quantity)                                      AS units_sold,
    ROUND(SUM(s.total_sales), 2)                         AS total_sales_usd,
    ROUND(SUM(s.profit), 2)                              AS total_profit_usd,
    ROUND((SUM(s.profit) / SUM(s.total_sales)) * 100, 2) AS profit_margin_pct
FROM sales s
INNER JOIN products p ON s.product_id = p.product_id
GROUP BY p.category, p.sub_category
ORDER BY total_sales_usd DESC;

-- ----------------------------------------------------------------------------
-- KPI 5: Region-wise Sales & Profit Performance
-- ----------------------------------------------------------------------------
SELECT
    o.region,
    COUNT(DISTINCT o.order_id)                           AS total_orders,
    COUNT(DISTINCT o.customer_id)                        AS unique_customers,
    SUM(s.quantity)                                      AS units_sold,
    ROUND(SUM(s.total_sales), 2)                         AS total_sales_usd,
    ROUND(SUM(s.profit), 2)                              AS total_profit_usd,
    ROUND((SUM(s.profit) / SUM(s.total_sales)) * 100, 2) AS profit_margin_pct,
    ROUND(
        SUM(s.total_sales) * 100.0 / SUM(SUM(s.total_sales)) OVER (),
        2
    )                                                    AS regional_sales_share_pct
FROM sales s
INNER JOIN orders o ON s.order_id = o.order_id
GROUP BY o.region
ORDER BY total_sales_usd DESC;

-- ----------------------------------------------------------------------------
-- KPI 6: Top 10 Products by Total Sales (and Profit)
-- ----------------------------------------------------------------------------
SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.sub_category,
    SUM(s.quantity)                                      AS units_sold,
    ROUND(SUM(s.total_sales), 2)                         AS total_sales_usd,
    ROUND(SUM(s.profit), 2)                              AS total_profit_usd,
    ROUND((SUM(s.profit) / SUM(s.total_sales)) * 100, 2) AS profit_margin_pct,
    DENSE_RANK() OVER (ORDER BY SUM(s.total_sales) DESC) AS sales_rank
FROM sales s
INNER JOIN products p ON s.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category, p.sub_category
ORDER BY total_sales_usd DESC
FETCH FIRST 10 ROWS ONLY;

-- ----------------------------------------------------------------------------
-- KPI 7: Top 15 Customers by Total Spend & Profit Contribution
-- ----------------------------------------------------------------------------
SELECT
    c.customer_id,
    c.customer_name,
    c.segment,
    COUNT(DISTINCT o.order_id)                           AS total_orders,
    SUM(s.quantity)                                      AS total_units,
    ROUND(SUM(s.total_sales), 2)                         AS total_spend_usd,
    ROUND(SUM(s.profit), 2)                              AS total_profit_usd,
    ROUND(SUM(s.total_sales) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value_usd,
    MAX(o.order_date)                                    AS last_order_date,
    DENSE_RANK() OVER (ORDER BY SUM(s.total_sales) DESC) AS customer_rank
FROM sales s
INNER JOIN orders o    ON s.order_id = o.order_id
INNER JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.customer_name, c.segment
ORDER BY total_spend_usd DESC
FETCH FIRST 15 ROWS ONLY;

-- ----------------------------------------------------------------------------
-- KPI 8: Year-over-Year (YoY) Sales & Profit Growth
-- ----------------------------------------------------------------------------
WITH yearly_sales AS (
    SELECT
        o.order_year,
        COUNT(DISTINCT o.order_id)   AS total_orders,
        SUM(s.quantity)              AS units_sold,
        ROUND(SUM(s.total_sales), 2) AS annual_sales_usd,
        ROUND(SUM(s.profit), 2)      AS annual_profit_usd
    FROM sales s
    INNER JOIN orders o ON s.order_id = o.order_id
    GROUP BY o.order_year
)
SELECT
    order_year,
    total_orders,
    units_sold,
    annual_sales_usd,
    LAG(annual_sales_usd) OVER (ORDER BY order_year) AS prev_year_sales_usd,
    ROUND(
        annual_sales_usd - LAG(annual_sales_usd) OVER (ORDER BY order_year),
        2
    ) AS yoy_sales_diff_usd,
    ROUND(
        (annual_sales_usd - LAG(annual_sales_usd) OVER (ORDER BY order_year))
        * 100.0
        / NULLIF(LAG(annual_sales_usd) OVER (ORDER BY order_year), 0),
        2
    ) AS yoy_sales_growth_pct,
    annual_profit_usd,
    ROUND(
        (annual_profit_usd - LAG(annual_profit_usd) OVER (ORDER BY order_year))
        * 100.0
        / NULLIF(LAG(annual_profit_usd) OVER (ORDER BY order_year), 0),
        2
    ) AS yoy_profit_growth_pct
FROM yearly_sales
ORDER BY order_year;

-- YoY Sales Growth Broken Down by Product Category
WITH category_yearly AS (
    SELECT
        p.category,
        o.order_year,
        ROUND(SUM(s.total_sales), 2) AS annual_sales_usd
    FROM sales s
    INNER JOIN orders o   ON s.order_id = o.order_id
    INNER JOIN products p ON s.product_id = p.product_id
    GROUP BY p.category, o.order_year
)
SELECT
    category,
    order_year,
    annual_sales_usd,
    LAG(annual_sales_usd) OVER (PARTITION BY category ORDER BY order_year) AS prev_year_sales_usd,
    ROUND(
        (annual_sales_usd - LAG(annual_sales_usd) OVER (PARTITION BY category ORDER BY order_year))
        * 100.0
        / NULLIF(LAG(annual_sales_usd) OVER (PARTITION BY category ORDER BY order_year), 0),
        2
    ) AS yoy_growth_pct
FROM category_yearly
ORDER BY category, order_year;
