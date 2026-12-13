-- ============================================================================
-- File:        03_etl_populate_tables.sql
-- Project:     Sales Performance Dashboard - Retail & E-Commerce (Phase 2)
-- Purpose:     Transforms staged Phase 1 cleaned CSV rows (STG_RETAIL_SALES)
--              into normalized 3NF tables: CUSTOMERS, PRODUCTS, ORDERS, SALES.
--              Includes post-load reconciliation checks.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. Load CUSTOMERS (650 unique customers)
--    Note: In Phase 1, rows with missing customer names were imputed with
--    'Unknown Customer'. Using NULLIF(..., 'Unknown Customer') preserves each
--    customer's canonical real name whenever available across their orders.
-- ----------------------------------------------------------------------------
MERGE INTO customers tgt
USING (
    SELECT
        customer_id,
        COALESCE(
            MAX(NULLIF(TRIM(customer_name), 'Unknown Customer')),
            'Unknown Customer'
        ) AS customer_name,
        MAX(TRIM(segment)) AS segment
    FROM stg_retail_sales
    GROUP BY customer_id
) src
ON (tgt.customer_id = src.customer_id)
WHEN MATCHED THEN
    UPDATE SET
        tgt.customer_name = src.customer_name,
        tgt.segment       = src.segment
WHEN NOT MATCHED THEN
    INSERT (customer_id, customer_name, segment)
    VALUES (src.customer_id, src.customer_name, src.segment);

-- ----------------------------------------------------------------------------
-- 2. Load PRODUCTS (23 unique SKUs)
-- ----------------------------------------------------------------------------
MERGE INTO products tgt
USING (
    SELECT
        product_id,
        MAX(TRIM(product_name)) AS product_name,
        MAX(TRIM(category))     AS category,
        MAX(TRIM(sub_category)) AS sub_category,
        MAX(unit_price)         AS unit_price,
        MAX(unit_cost)          AS unit_cost
    FROM stg_retail_sales
    GROUP BY product_id
) src
ON (tgt.product_id = src.product_id)
WHEN MATCHED THEN
    UPDATE SET
        tgt.product_name = src.product_name,
        tgt.category     = src.category,
        tgt.sub_category = src.sub_category,
        tgt.unit_price   = src.unit_price,
        tgt.unit_cost    = src.unit_cost
WHEN NOT MATCHED THEN
    INSERT (product_id, product_name, category, sub_category, unit_price, unit_cost)
    VALUES (src.product_id, src.product_name, src.category, src.sub_category, src.unit_price, src.unit_cost);

-- ----------------------------------------------------------------------------
-- 3. Load ORDERS (4,049 unique order headers)
--    Note: On rare multi-line orders where one line had missing ship_mode
--    imputed to 'Standard Class', STATS_MODE resolves one canonical ship_mode.
-- ----------------------------------------------------------------------------
MERGE INTO orders tgt
USING (
    SELECT
        order_id,
        MAX(customer_id)      AS customer_id,
        MIN(order_date)       AS order_date,
        MAX(ship_date)        AS ship_date,
        MAX(order_year)       AS order_year,
        MAX(order_quarter)    AS order_quarter,
        MAX(order_month)      AS order_month,
        MAX(order_month_name) AS order_month_name,
        MAX(ship_days)        AS ship_days,
        MAX(sales_channel)    AS sales_channel,
        STATS_MODE(ship_mode) AS ship_mode,
        MAX(city)             AS city,
        MAX(region)           AS region
    FROM stg_retail_sales
    GROUP BY order_id
) src
ON (tgt.order_id = src.order_id)
WHEN MATCHED THEN
    UPDATE SET
        tgt.customer_id      = src.customer_id,
        tgt.order_date       = src.order_date,
        tgt.ship_date        = src.ship_date,
        tgt.order_year       = src.order_year,
        tgt.order_quarter    = src.order_quarter,
        tgt.order_month      = src.order_month,
        tgt.order_month_name = src.order_month_name,
        tgt.ship_days        = src.ship_days,
        tgt.sales_channel    = src.sales_channel,
        tgt.ship_mode        = src.ship_mode,
        tgt.city             = src.city,
        tgt.region           = src.region
WHEN NOT MATCHED THEN
    INSERT (
        order_id, customer_id, order_date, ship_date, order_year,
        order_quarter, order_month, order_month_name, ship_days,
        sales_channel, ship_mode, city, region
    )
    VALUES (
        src.order_id, src.customer_id, src.order_date, src.ship_date, src.order_year,
        src.order_quarter, src.order_month, src.order_month_name, src.ship_days,
        src.sales_channel, src.ship_mode, src.city, src.region
    );

-- ----------------------------------------------------------------------------
-- 4. Load SALES (4,892 order line items)
-- ----------------------------------------------------------------------------
MERGE INTO sales tgt
USING (
    SELECT
        order_id,
        product_id,
        unit_price,
        quantity,
        discount,
        gross_sales,
        discount_amount,
        total_sales,
        unit_cost,
        total_cost,
        profit,
        profit_margin_pct,
        data_source
    FROM stg_retail_sales
) src
ON (tgt.order_id = src.order_id AND tgt.product_id = src.product_id)
WHEN MATCHED THEN
    UPDATE SET
        tgt.unit_price        = src.unit_price,
        tgt.quantity          = src.quantity,
        tgt.discount          = src.discount,
        tgt.gross_sales       = src.gross_sales,
        tgt.discount_amount   = src.discount_amount,
        tgt.total_sales       = src.total_sales,
        tgt.unit_cost         = src.unit_cost,
        tgt.total_cost        = src.total_cost,
        tgt.profit            = src.profit,
        tgt.profit_margin_pct = src.profit_margin_pct,
        tgt.data_source       = src.data_source
WHEN NOT MATCHED THEN
    INSERT (
        order_id, product_id, unit_price, quantity, discount,
        gross_sales, discount_amount, total_sales, unit_cost,
        total_cost, profit, profit_margin_pct, data_source
    )
    VALUES (
        src.order_id, src.product_id, src.unit_price, src.quantity, src.discount,
        src.gross_sales, src.discount_amount, src.total_sales, src.unit_cost,
        src.total_cost, src.profit, src.profit_margin_pct, src.data_source
    );

COMMIT;

-- ----------------------------------------------------------------------------
-- 5. Post-Load Reconciliation & Referential Integrity Checks
-- ----------------------------------------------------------------------------
SELECT 'CUSTOMERS' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL
SELECT 'PRODUCTS',  COUNT(*) FROM products
UNION ALL
SELECT 'ORDERS',    COUNT(*) FROM orders
UNION ALL
SELECT 'SALES',     COUNT(*) FROM sales
UNION ALL
SELECT 'STG_RETAIL_SALES', COUNT(*) FROM stg_retail_sales;

SELECT
    COUNT(*)                         AS sales_line_count,
    COUNT(DISTINCT o.order_id)       AS order_count,
    ROUND(SUM(s.total_sales), 2)     AS total_sales_usd,
    ROUND(SUM(s.total_cost), 2)      AS total_cost_usd,
    ROUND(SUM(s.profit), 2)          AS total_profit_usd
FROM sales s
INNER JOIN orders o
    ON s.order_id = o.order_id;
