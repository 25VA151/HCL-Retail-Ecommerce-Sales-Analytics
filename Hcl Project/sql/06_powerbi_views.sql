-- ============================================================================
-- File:        06_powerbi_views.sql
-- Project:     Sales Performance Dashboard - Retail & E-Commerce (Phase 2)
-- Purpose:     Creates Power BI-optimized Oracle SQL views for DirectQuery
--              or Import mode in Phase 3:
--                1. VW_PBI_SALES_FACT_DETAIL
--                2. VW_PBI_MONTHLY_PERFORMANCE
--                3. VW_PBI_CATEGORY_REGION_SUMMARY
--                4. VW_PBI_PRODUCT_PERFORMANCE
--                5. VW_PBI_CUSTOMER_SUMMARY
--                6. VW_PBI_YOY_GROWTH
-- ============================================================================

-- ----------------------------------------------------------------------------
-- View 1: VW_PBI_SALES_FACT_DETAIL
--         Master denormalized fact + dimension view for flexible Power BI
--         slicing across dates, channels, regions, customers, and products.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_pbi_sales_fact_detail AS
SELECT
    s.sale_id,
    o.order_id,
    o.order_date,
    o.ship_date,
    o.order_year,
    o.order_quarter,
    o.order_month,
    o.order_month_name,
    o.ship_days,
    o.sales_channel,
    o.ship_mode,
    c.customer_id,
    c.customer_name,
    c.segment,
    o.city,
    o.region,
    p.product_id,
    p.product_name,
    p.category,
    p.sub_category,
    s.unit_price,
    s.quantity,
    s.discount,
    s.gross_sales,
    s.discount_amount,
    s.total_sales,
    s.unit_cost,
    s.total_cost,
    s.profit,
    s.profit_margin_pct,
    s.data_source
FROM sales s
INNER JOIN orders o    ON s.order_id = o.order_id
INNER JOIN customers c ON o.customer_id = c.customer_id
INNER JOIN products p  ON s.product_id = p.product_id;

-- ----------------------------------------------------------------------------
-- View 2: VW_PBI_MONTHLY_PERFORMANCE
--         Monthly KPI trend view with MoM growth and YTD cumulative totals.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_pbi_monthly_performance AS
WITH monthly_base AS (
    SELECT
        o.order_year,
        o.order_quarter,
        o.order_month,
        o.order_month_name,
        COUNT(DISTINCT o.order_id)   AS total_orders,
        COUNT(DISTINCT o.customer_id) AS active_customers,
        SUM(s.quantity)              AS units_sold,
        ROUND(SUM(s.gross_sales), 2) AS gross_sales,
        ROUND(SUM(s.total_sales), 2) AS total_sales,
        ROUND(SUM(s.total_cost), 2)  AS total_cost,
        ROUND(SUM(s.profit), 2)      AS total_profit
    FROM sales s
    INNER JOIN orders o ON s.order_id = o.order_id
    GROUP BY o.order_year, o.order_quarter, o.order_month, o.order_month_name
)
SELECT
    order_year,
    order_quarter,
    order_month,
    order_month_name,
    total_orders,
    active_customers,
    units_sold,
    gross_sales,
    total_sales,
    total_cost,
    total_profit,
    ROUND((total_profit / NULLIF(total_sales, 0)) * 100, 2) AS profit_margin_pct,
    ROUND(total_sales / NULLIF(total_orders, 0), 2)         AS avg_order_value,
    LAG(total_sales, 1) OVER (ORDER BY order_month)         AS prev_month_sales,
    ROUND(
        (total_sales - LAG(total_sales, 1) OVER (ORDER BY order_month))
        * 100.0
        / NULLIF(LAG(total_sales, 1) OVER (ORDER BY order_month), 0),
        2
    ) AS mom_sales_growth_pct,
    ROUND(
        SUM(total_sales) OVER (
            PARTITION BY order_year
            ORDER BY order_month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ),
        2
    ) AS ytd_cumulative_sales
FROM monthly_base;

-- ----------------------------------------------------------------------------
-- View 3: VW_PBI_CATEGORY_REGION_SUMMARY
--         Pre-aggregated matrix by Year, Channel, Region, Category & Sub-Cat.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_pbi_category_region_summary AS
SELECT
    o.order_year,
    o.sales_channel,
    o.region,
    p.category,
    p.sub_category,
    COUNT(DISTINCT o.order_id)                           AS total_orders,
    SUM(s.quantity)                                      AS units_sold,
    ROUND(SUM(s.total_sales), 2)                         AS total_sales,
    ROUND(SUM(s.total_cost), 2)                          AS total_cost,
    ROUND(SUM(s.profit), 2)                              AS total_profit,
    ROUND((SUM(s.profit) / NULLIF(SUM(s.total_sales), 0)) * 100, 2) AS profit_margin_pct
FROM sales s
INNER JOIN orders o   ON s.order_id = o.order_id
INNER JOIN products p ON s.product_id = p.product_id
GROUP BY o.order_year, o.sales_channel, o.region, p.category, p.sub_category;

-- ----------------------------------------------------------------------------
-- View 4: VW_PBI_PRODUCT_PERFORMANCE
--         SKU-level performance, average discount, and overall revenue rank.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_pbi_product_performance AS
SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.sub_category,
    p.unit_price,
    p.unit_cost,
    COUNT(DISTINCT s.order_id)                           AS order_count,
    SUM(s.quantity)                                      AS units_sold,
    ROUND(AVG(s.discount) * 100, 2)                      AS avg_discount_pct,
    ROUND(SUM(s.total_sales), 2)                         AS total_sales,
    ROUND(SUM(s.total_cost), 2)                          AS total_cost,
    ROUND(SUM(s.profit), 2)                              AS total_profit,
    ROUND((SUM(s.profit) / NULLIF(SUM(s.total_sales), 0)) * 100, 2) AS profit_margin_pct,
    DENSE_RANK() OVER (ORDER BY SUM(s.total_sales) DESC) AS revenue_rank,
    DENSE_RANK() OVER (ORDER BY SUM(s.profit) DESC)      AS profit_rank
FROM products p
INNER JOIN sales s ON p.product_id = s.product_id
GROUP BY p.product_id, p.product_name, p.category, p.sub_category, p.unit_price, p.unit_cost;

-- ----------------------------------------------------------------------------
-- View 5: VW_PBI_CUSTOMER_SUMMARY
--         Customer lifetime value, order frequency, recency, and value tier.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_pbi_customer_summary AS
SELECT
    c.customer_id,
    c.customer_name,
    c.segment,
    COUNT(DISTINCT o.order_id)                           AS total_orders,
    SUM(s.quantity)                                      AS total_units,
    ROUND(SUM(s.total_sales), 2)                         AS lifetime_sales,
    ROUND(SUM(s.profit), 2)                              AS lifetime_profit,
    ROUND(SUM(s.total_sales) / NULLIF(COUNT(DISTINCT o.order_id), 0), 2) AS avg_order_value,
    MIN(o.order_date)                                    AS first_order_date,
    MAX(o.order_date)                                    AS last_order_date,
    CASE
        WHEN SUM(s.total_sales) >= 8000 THEN 'Platinum'
        WHEN SUM(s.total_sales) >= 4000 THEN 'Gold'
        WHEN SUM(s.total_sales) >= 1500 THEN 'Silver'
        ELSE 'Standard'
    END                                                  AS customer_value_tier
FROM customers c
INNER JOIN orders o ON c.customer_id = o.customer_id
INNER JOIN sales s  ON o.order_id = s.order_id
GROUP BY c.customer_id, c.customer_name, c.segment;

-- ----------------------------------------------------------------------------
-- View 6: VW_PBI_YOY_GROWTH
--         Annual YoY sales & profit growth view for executive scorecards.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_pbi_yoy_growth AS
WITH annual_base AS (
    SELECT
        o.order_year,
        COUNT(DISTINCT o.order_id)   AS total_orders,
        SUM(s.quantity)              AS units_sold,
        ROUND(SUM(s.total_sales), 2) AS total_sales,
        ROUND(SUM(s.profit), 2)      AS total_profit
    FROM sales s
    INNER JOIN orders o ON s.order_id = o.order_id
    GROUP BY o.order_year
)
SELECT
    order_year,
    total_orders,
    units_sold,
    total_sales,
    LAG(total_sales) OVER (ORDER BY order_year) AS prev_year_sales,
    ROUND(total_sales - LAG(total_sales) OVER (ORDER BY order_year), 2) AS yoy_sales_diff,
    ROUND(
        (total_sales - LAG(total_sales) OVER (ORDER BY order_year))
        * 100.0
        / NULLIF(LAG(total_sales) OVER (ORDER BY order_year), 0),
        2
    ) AS yoy_sales_growth_pct,
    total_profit,
    LAG(total_profit) OVER (ORDER BY order_year) AS prev_year_profit,
    ROUND(
        (total_profit - LAG(total_profit) OVER (ORDER BY order_year))
        * 100.0
        / NULLIF(LAG(total_profit) OVER (ORDER BY order_year), 0),
        2
    ) AS yoy_profit_growth_pct
FROM annual_base;

COMMIT;
