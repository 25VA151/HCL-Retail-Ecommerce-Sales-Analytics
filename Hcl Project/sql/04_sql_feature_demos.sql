-- ============================================================================
-- File:        04_sql_feature_demos.sql
-- Project:     Sales Performance Dashboard - Retail & E-Commerce (Phase 2)
-- Purpose:     Demonstrates core and advanced Oracle SQL techniques against
--              the normalized schema (CUSTOMERS, PRODUCTS, ORDERS, SALES):
--                1. SELECT, WHERE, ORDER BY
--                2. GROUP BY & HAVING
--                3. INNER JOIN & LEFT JOIN
--                4. Subqueries (Scalar, IN, Correlated)
--                5. Aggregate Functions (SUM, AVG, MIN, MAX, COUNT, STDDEV)
--                6. Window Functions (RANK, DENSE_RANK, ROW_NUMBER, LAG, Running SUM)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. SELECT, WHERE, ORDER BY
--    Retrieve high-value E-Commerce Technology line items in 2025,
--    sorted from highest net sales to lowest.
-- ----------------------------------------------------------------------------
SELECT
    o.order_id,
    o.order_date,
    o.region,
    p.product_name,
    s.quantity,
    s.discount,
    s.total_sales,
    s.profit
FROM sales s
INNER JOIN orders o   ON s.order_id = o.order_id
INNER JOIN products p ON s.product_id = p.product_id
WHERE o.order_year    = 2025
  AND o.sales_channel = 'E-Commerce'
  AND p.category      = 'Technology'
  AND s.total_sales  >= 1000
ORDER BY s.total_sales DESC, o.order_date ASC
FETCH FIRST 20 ROWS ONLY;

-- ----------------------------------------------------------------------------
-- 2. GROUP BY and HAVING
--    Identify cities generating at least $200,000 in net revenue with
--    average profit margin above 38%.
-- ----------------------------------------------------------------------------
SELECT
    o.region,
    o.city,
    COUNT(DISTINCT o.order_id)                                AS order_count,
    SUM(s.quantity)                                           AS units_sold,
    ROUND(SUM(s.total_sales), 2)                              AS total_sales,
    ROUND(SUM(s.profit), 2)                                   AS total_profit,
    ROUND((SUM(s.profit) / SUM(s.total_sales)) * 100, 2)      AS profit_margin_pct
FROM sales s
INNER JOIN orders o ON s.order_id = o.order_id
GROUP BY o.region, o.city
HAVING SUM(s.total_sales) >= 200000
   AND (SUM(s.profit) / SUM(s.total_sales)) * 100 > 38
ORDER BY total_sales DESC;

-- ----------------------------------------------------------------------------
-- 3A. INNER JOIN
--     Join all four normalized tables (SALES -> ORDERS -> CUSTOMERS -> PRODUCTS)
--     to summarize revenue and profit by Customer Segment and Product Category.
-- ----------------------------------------------------------------------------
SELECT
    c.segment,
    p.category,
    COUNT(DISTINCT o.order_id)   AS unique_orders,
    SUM(s.quantity)              AS total_units,
    ROUND(SUM(s.total_sales), 2) AS net_sales,
    ROUND(SUM(s.profit), 2)      AS net_profit
FROM sales s
INNER JOIN orders o    ON s.order_id = o.order_id
INNER JOIN customers c ON o.customer_id = c.customer_id
INNER JOIN products p  ON s.product_id = p.product_id
GROUP BY c.segment, p.category
ORDER BY c.segment, net_sales DESC;

-- ----------------------------------------------------------------------------
-- 3B. LEFT JOIN
--     Audit all customers (left table) against 2025 orders (right table
--     filtered in ON clause) to identify active vs. dormant customers in 2025.
-- ----------------------------------------------------------------------------
SELECT
    c.customer_id,
    c.customer_name,
    c.segment,
    COUNT(DISTINCT o.order_id)                 AS orders_2025,
    ROUND(COALESCE(SUM(s.total_sales), 0), 2)  AS sales_2025,
    CASE
        WHEN COUNT(o.order_id) = 0 THEN 'No 2025 Orders'
        ELSE 'Active in 2025'
    END                                        AS activity_status_2025
FROM customers c
LEFT JOIN orders o
    ON c.customer_id = o.customer_id
   AND o.order_year  = 2025
LEFT JOIN sales s
    ON o.order_id = s.order_id
GROUP BY c.customer_id, c.customer_name, c.segment
ORDER BY orders_2025 ASC, sales_2025 DESC
FETCH FIRST 25 ROWS ONLY;

-- ----------------------------------------------------------------------------
-- 4. Subqueries (Scalar, IN, and Correlated Subqueries)
--    Find products whose total revenue exceeds the overall average product
--    revenue, and show each product's share of total company sales.
-- ----------------------------------------------------------------------------
SELECT
    p.product_id,
    p.product_name,
    p.category,
    ROUND(SUM(s.total_sales), 2) AS product_sales,
    ROUND(
        (SELECT AVG(prod_rev)
         FROM (
             SELECT SUM(total_sales) AS prod_rev
             FROM sales
             GROUP BY product_id
         )),
        2
    ) AS avg_product_revenue,
    ROUND(
        SUM(s.total_sales) * 100.0 / (SELECT SUM(total_sales) FROM sales),
        2
    ) AS pct_of_company_sales
FROM sales s
INNER JOIN products p ON s.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category
HAVING SUM(s.total_sales) > (
    SELECT AVG(prod_rev)
    FROM (
        SELECT SUM(total_sales) AS prod_rev
        FROM sales
        GROUP BY product_id
    )
)
ORDER BY product_sales DESC;

-- Correlated Subquery: Orders whose total order value exceeds their region's average order value
SELECT
    ord_totals.order_id,
    ord_totals.region,
    ord_totals.order_year,
    ord_totals.order_sales
FROM (
    SELECT
        o.order_id,
        o.region,
        o.order_year,
        ROUND(SUM(s.total_sales), 2) AS order_sales
    FROM orders o
    INNER JOIN sales s ON o.order_id = s.order_id
    GROUP BY o.order_id, o.region, o.order_year
) ord_totals
WHERE ord_totals.order_sales > (
    SELECT AVG(reg_orders.order_sales)
    FROM (
        SELECT
            o2.order_id,
            o2.region,
            SUM(s2.total_sales) AS order_sales
        FROM orders o2
        INNER JOIN sales s2 ON o2.order_id = s2.order_id
        GROUP BY o2.order_id, o2.region
    ) reg_orders
    WHERE reg_orders.region = ord_totals.region
)
ORDER BY ord_totals.order_sales DESC
FETCH FIRST 20 ROWS ONLY;

-- ----------------------------------------------------------------------------
-- 5. Aggregate Functions
--    Statistical profile of order line sales and profit by Sales Channel.
-- ----------------------------------------------------------------------------
SELECT
    o.sales_channel,
    COUNT(*)                              AS line_item_count,
    COUNT(DISTINCT o.order_id)            AS unique_orders,
    SUM(s.quantity)                       AS total_units,
    ROUND(SUM(s.total_sales), 2)          AS total_revenue,
    ROUND(AVG(s.total_sales), 2)          AS avg_line_sales,
    ROUND(MIN(s.total_sales), 2)          AS min_line_sales,
    ROUND(MAX(s.total_sales), 2)          AS max_line_sales,
    ROUND(STDDEV(s.total_sales), 2)       AS stddev_line_sales,
    ROUND(SUM(s.profit), 2)               AS total_profit,
    ROUND(AVG(s.profit_margin_pct), 2)    AS avg_line_margin_pct
FROM sales s
INNER JOIN orders o ON s.order_id = o.order_id
GROUP BY o.sales_channel
ORDER BY total_revenue DESC;

-- ----------------------------------------------------------------------------
-- 6. Window Functions
--    (A) Rank top products within each Category using DENSE_RANK & ROW_NUMBER,
--        and compute % share of category revenue with SUM() OVER (PARTITION BY).
-- ----------------------------------------------------------------------------
WITH product_category_sales AS (
    SELECT
        p.category,
        p.product_id,
        p.product_name,
        ROUND(SUM(s.total_sales), 2) AS total_sales,
        ROUND(SUM(s.profit), 2)      AS total_profit
    FROM sales s
    INNER JOIN products p ON s.product_id = p.product_id
    GROUP BY p.category, p.product_id, p.product_name
)
SELECT
    category,
    product_id,
    product_name,
    total_sales,
    total_profit,
    RANK()       OVER (PARTITION BY category ORDER BY total_sales DESC) AS category_rank,
    DENSE_RANK() OVER (ORDER BY total_sales DESC)                       AS overall_dense_rank,
    ROUND(
        total_sales * 100.0 / SUM(total_sales) OVER (PARTITION BY category),
        2
    )                                                                   AS pct_of_category_sales
FROM product_category_sales
ORDER BY category, category_rank;

--    (B) Running cumulative revenue and Month-over-Month (MoM) change with LAG()
WITH monthly_totals AS (
    SELECT
        o.order_year,
        o.order_month,
        ROUND(SUM(s.total_sales), 2) AS monthly_sales
    FROM sales s
    INNER JOIN orders o ON s.order_id = o.order_id
    GROUP BY o.order_year, o.order_month
)
SELECT
    order_year,
    order_month,
    monthly_sales,
    ROUND(
        SUM(monthly_sales) OVER (
            PARTITION BY order_year
            ORDER BY order_month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ),
        2
    ) AS ytd_cumulative_sales,
    LAG(monthly_sales, 1) OVER (ORDER BY order_month) AS prev_month_sales,
    ROUND(
        (monthly_sales - LAG(monthly_sales, 1) OVER (ORDER BY order_month))
        * 100.0
        / NULLIF(LAG(monthly_sales, 1) OVER (ORDER BY order_month), 0),
        2
    ) AS mom_growth_pct
FROM monthly_totals
ORDER BY order_month;
