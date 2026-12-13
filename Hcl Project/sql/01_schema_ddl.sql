-- ============================================================================
-- File:        01_schema_ddl.sql
-- Project:     Sales Performance Dashboard - Retail & E-Commerce (Phase 2)
-- Target DBMS: Oracle Database 19c / 21c / 23ai / Oracle XE
-- Purpose:     Creates staging table and normalized 3NF relational schema
--              (CUSTOMERS, PRODUCTS, ORDERS, SALES) with PKs, FKs, CHECK
--              constraints, and analytical indexes.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 0. Safe Cleanup (Idempotent re-run support; ignores ORA-00942 if not exists)
-- ----------------------------------------------------------------------------
BEGIN
    FOR v_name IN (
        SELECT view_name AS obj_name, 'VIEW' AS obj_type
        FROM user_views
        WHERE view_name IN (
            'VW_PBI_SALES_FACT_DETAIL',
            'VW_PBI_MONTHLY_PERFORMANCE',
            'VW_PBI_CATEGORY_REGION_SUMMARY',
            'VW_PBI_PRODUCT_PERFORMANCE',
            'VW_PBI_CUSTOMER_SUMMARY',
            'VW_PBI_YOY_GROWTH'
        )
        UNION ALL
        SELECT table_name AS obj_name, 'TABLE' AS obj_type
        FROM user_tables
        WHERE table_name IN (
            'SALES',
            'ORDERS',
            'PRODUCTS',
            'CUSTOMERS',
            'STG_RETAIL_SALES'
        )
    ) LOOP
        IF v_name.obj_type = 'VIEW' THEN
            EXECUTE IMMEDIATE 'DROP VIEW ' || v_name.obj_name;
        ELSE
            EXECUTE IMMEDIATE 'DROP TABLE ' || v_name.obj_name || ' CASCADE CONSTRAINTS PURGE';
        END IF;
    END LOOP;
END;
/

-- ----------------------------------------------------------------------------
-- 1. Staging Table: STG_RETAIL_SALES
--    1-to-1 layout with data/processed/retail_ecommerce_sales_cleaned.csv
-- ----------------------------------------------------------------------------
CREATE TABLE stg_retail_sales (
    order_id          VARCHAR2(20)   NOT NULL,
    order_date        DATE           NOT NULL,
    ship_date         DATE           NOT NULL,
    order_year        NUMBER(4)      NOT NULL,
    order_quarter     VARCHAR2(4)    NOT NULL,
    order_month       VARCHAR2(7)    NOT NULL,
    order_month_name  VARCHAR2(10)   NOT NULL,
    ship_days         NUMBER(5)      NOT NULL,
    sales_channel     VARCHAR2(25)   NOT NULL,
    ship_mode         VARCHAR2(25)   NOT NULL,
    customer_id       VARCHAR2(20)   NOT NULL,
    customer_name     VARCHAR2(100)  NOT NULL,
    segment           VARCHAR2(25)   NOT NULL,
    city              VARCHAR2(50)   NOT NULL,
    region            VARCHAR2(20)   NOT NULL,
    product_id        VARCHAR2(20)   NOT NULL,
    category          VARCHAR2(50)   NOT NULL,
    sub_category      VARCHAR2(50)   NOT NULL,
    product_name      VARCHAR2(120)  NOT NULL,
    unit_price        NUMBER(10, 2)  NOT NULL,
    quantity          NUMBER(10)     NOT NULL,
    discount          NUMBER(5, 4)   NOT NULL,
    gross_sales       NUMBER(12, 2)  NOT NULL,
    discount_amount   NUMBER(12, 2)  NOT NULL,
    total_sales       NUMBER(12, 2)  NOT NULL,
    unit_cost         NUMBER(10, 2)  NOT NULL,
    total_cost        NUMBER(12, 2)  NOT NULL,
    profit            NUMBER(12, 2)  NOT NULL,
    profit_margin_pct NUMBER(7, 2)   NOT NULL,
    data_source       VARCHAR2(40)   NOT NULL
);

COMMENT ON TABLE stg_retail_sales IS 'Phase 1 cleaned CSV landing table prior to 3NF normalization.';

-- ----------------------------------------------------------------------------
-- 2. Dimension Table: CUSTOMERS
-- ----------------------------------------------------------------------------
CREATE TABLE customers (
    customer_id   VARCHAR2(20)   NOT NULL,
    customer_name VARCHAR2(100)  NOT NULL,
    segment       VARCHAR2(25)   NOT NULL,
    created_at    TIMESTAMP      DEFAULT SYSTIMESTAMP NOT NULL,
    CONSTRAINT pk_customers PRIMARY KEY (customer_id),
    CONSTRAINT chk_customers_segment CHECK (
        segment IN ('Consumer', 'Corporate', 'Home Office')
    )
);

COMMENT ON TABLE customers IS 'Customer master dimension (1 row per unique customer_id).';

-- ----------------------------------------------------------------------------
-- 3. Dimension Table: PRODUCTS
-- ----------------------------------------------------------------------------
CREATE TABLE products (
    product_id    VARCHAR2(20)   NOT NULL,
    product_name  VARCHAR2(120)  NOT NULL,
    category      VARCHAR2(50)   NOT NULL,
    sub_category  VARCHAR2(50)   NOT NULL,
    unit_price    NUMBER(10, 2)  NOT NULL,
    unit_cost     NUMBER(10, 2)  NOT NULL,
    created_at    TIMESTAMP      DEFAULT SYSTIMESTAMP NOT NULL,
    CONSTRAINT pk_products PRIMARY KEY (product_id),
    CONSTRAINT uq_products_name UNIQUE (product_name),
    CONSTRAINT chk_products_price CHECK (unit_price > 0),
    CONSTRAINT chk_products_cost CHECK (unit_cost >= 0)
);

COMMENT ON TABLE products IS 'Product SKU catalog dimension (1 row per unique product_id).';

-- ----------------------------------------------------------------------------
-- 4. Header Entity Table: ORDERS
-- ----------------------------------------------------------------------------
CREATE TABLE orders (
    order_id          VARCHAR2(20)  NOT NULL,
    customer_id       VARCHAR2(20)  NOT NULL,
    order_date        DATE          NOT NULL,
    ship_date         DATE          NOT NULL,
    order_year        NUMBER(4)     NOT NULL,
    order_quarter     VARCHAR2(4)   NOT NULL,
    order_month       VARCHAR2(7)   NOT NULL,
    order_month_name  VARCHAR2(10)  NOT NULL,
    ship_days         NUMBER(5)     NOT NULL,
    sales_channel     VARCHAR2(25)  NOT NULL,
    ship_mode         VARCHAR2(25)  NOT NULL,
    city              VARCHAR2(50)  NOT NULL,
    region            VARCHAR2(20)  NOT NULL,
    CONSTRAINT pk_orders PRIMARY KEY (order_id),
    CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id)
        REFERENCES customers (customer_id),
    CONSTRAINT chk_orders_dates CHECK (ship_date >= order_date),
    CONSTRAINT chk_orders_ship_days CHECK (ship_days >= 0),
    CONSTRAINT chk_orders_channel CHECK (
        sales_channel IN ('E-Commerce', 'Retail Store')
    ),
    CONSTRAINT chk_orders_ship_mode CHECK (
        ship_mode IN ('First Class', 'Same Day', 'Second Class', 'Standard Class')
    ),
    CONSTRAINT chk_orders_region CHECK (
        region IN ('Central', 'East', 'North', 'South', 'West')
    )
);

COMMENT ON TABLE orders IS 'Order header table linking each order_id to a customer, date, channel, and geography.';

-- ----------------------------------------------------------------------------
-- 5. Fact / Line-Item Table: SALES
-- ----------------------------------------------------------------------------
CREATE TABLE sales (
    sale_id           NUMBER GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    order_id          VARCHAR2(20)   NOT NULL,
    product_id        VARCHAR2(20)   NOT NULL,
    unit_price        NUMBER(10, 2)  NOT NULL,
    quantity          NUMBER(10)     NOT NULL,
    discount          NUMBER(5, 4)   NOT NULL,
    gross_sales       NUMBER(12, 2)  NOT NULL,
    discount_amount   NUMBER(12, 2)  NOT NULL,
    total_sales       NUMBER(12, 2)  NOT NULL,
    unit_cost         NUMBER(10, 2)  NOT NULL,
    total_cost        NUMBER(12, 2)  NOT NULL,
    profit            NUMBER(12, 2)  NOT NULL,
    profit_margin_pct NUMBER(7, 2)   NOT NULL,
    data_source       VARCHAR2(40)   NOT NULL,
    CONSTRAINT pk_sales PRIMARY KEY (sale_id),
    CONSTRAINT fk_sales_order FOREIGN KEY (order_id)
        REFERENCES orders (order_id),
    CONSTRAINT fk_sales_product FOREIGN KEY (product_id)
        REFERENCES products (product_id),
    CONSTRAINT uq_sales_order_product UNIQUE (order_id, product_id),
    CONSTRAINT chk_sales_qty CHECK (quantity > 0),
    CONSTRAINT chk_sales_discount CHECK (discount >= 0 AND discount < 1),
    CONSTRAINT chk_sales_total CHECK (total_sales > 0)
);

COMMENT ON TABLE sales IS 'Order line-item sales fact table with revenue, cost, and profit metrics.';

-- ----------------------------------------------------------------------------
-- 6. Analytical Indexes for Join & Dashboard Performance
-- ----------------------------------------------------------------------------
CREATE INDEX idx_orders_customer  ON orders (customer_id);
CREATE INDEX idx_orders_date      ON orders (order_date);
CREATE INDEX idx_orders_year_mo   ON orders (order_year, order_month);
CREATE INDEX idx_orders_region    ON orders (region);
CREATE INDEX idx_orders_channel   ON orders (sales_channel);
CREATE INDEX idx_sales_order      ON sales (order_id);
CREATE INDEX idx_sales_product    ON sales (product_id);
CREATE INDEX idx_products_cat     ON products (category, sub_category);
CREATE INDEX idx_customers_seg    ON customers (segment);

COMMIT;
