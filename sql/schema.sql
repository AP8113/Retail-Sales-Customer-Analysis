-- =============================================================================
-- Retail Sales & Customer Performance Analysis — SQLite Schema (Olist)
-- =============================================================================
-- Dataset: Brazilian E-Commerce Public Dataset by Olist (normalized + star fact)
-- Primary Grain (`retail_transactions` / `order_items`):
--   One row = one item unit sold (quantity = 1), keyed by (order_id, order_item_id).
--   Distinct order counts MUST use COUNT(DISTINCT order_id), never COUNT(*).
--   Person-level customer counts MUST use customer_unique_id, never customer_id.
-- Revenue Basis:
--   Primary realized KPIs filter `order_status = 'delivered'` and use `revenue`
--   (= item `price` in BRL, excluding freight). All order statuses remain
--   preserved in the normalized `orders` and `order_items` tables below.
-- Unsupported Fields (omitted per PRD Sec. 4.3):
--   No product_name, no customer_segment, no cost/profit, no return indicator.
-- =============================================================================

PRAGMA foreign_keys = ON;

-- -----------------------------------------------------------------------------
-- Normalized Relational Tables (All Statuses & Audit Flags Preserved)
-- -----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS customers (
    customer_id              TEXT PRIMARY KEY,          -- Order-level token
    customer_unique_id       TEXT NOT NULL,             -- Person-level customer ID
    customer_zip_code_prefix TEXT NOT NULL,             -- Zero-padded 5-char CEP prefix
    customer_city            TEXT NOT NULL,
    customer_state           TEXT NOT NULL,             -- 2-letter Brazilian UF
    customer_region          TEXT NOT NULL              -- Derived IBGE 5-region
);

CREATE TABLE IF NOT EXISTS sellers (
    seller_id                TEXT PRIMARY KEY,
    seller_zip_code_prefix   TEXT NOT NULL,
    seller_city              TEXT NOT NULL,             -- Normalized city name
    seller_state             TEXT NOT NULL,
    seller_region            TEXT NOT NULL,             -- Derived IBGE 5-region
    seller_city_raw          TEXT,                      -- Original raw string for audit
    is_seller_city_modified  INTEGER NOT NULL CHECK (is_seller_city_modified IN (0, 1))
);

CREATE TABLE IF NOT EXISTS products (
    product_id                 TEXT PRIMARY KEY,
    category                   TEXT NOT NULL,           -- English category ('unknown' if null in raw)
    category_pt                TEXT,                    -- Original Portuguese category (nullable)
    product_name_length        REAL,
    product_description_length REAL,
    product_photos_qty         REAL,
    product_weight_g           REAL,
    product_length_cm          REAL,
    product_height_cm          REAL,
    product_width_cm           REAL,
    is_missing_category_raw    INTEGER NOT NULL CHECK (is_missing_category_raw IN (0, 1)),
    is_weight_anomaly          INTEGER NOT NULL CHECK (is_weight_anomaly IN (0, 1)),
    is_dimension_missing       INTEGER NOT NULL CHECK (is_dimension_missing IN (0, 1))
);

CREATE TABLE IF NOT EXISTS orders (
    order_id                      TEXT PRIMARY KEY,
    customer_id                   TEXT NOT NULL,
    order_status                  TEXT NOT NULL,
    order_purchase_timestamp      TEXT NOT NULL,        -- ISO-8601
    order_approved_at             TEXT,
    order_delivered_carrier_date  TEXT,
    order_delivered_customer_date TEXT,
    order_estimated_delivery_date TEXT NOT NULL,
    is_date_anomaly               INTEGER NOT NULL CHECK (is_date_anomaly IN (0, 1)),
    is_partial_month              INTEGER NOT NULL CHECK (is_partial_month IN (0, 1)),
    FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
);

CREATE TABLE IF NOT EXISTS order_items (
    order_id                  TEXT NOT NULL,
    order_item_id             INTEGER NOT NULL,
    product_id                TEXT NOT NULL,
    seller_id                 TEXT NOT NULL,
    shipping_limit_date       TEXT NOT NULL,
    price                     REAL NOT NULL CHECK (price >= 0),
    freight_value             REAL NOT NULL CHECK (freight_value >= 0),
    quantity                  INTEGER NOT NULL CHECK (quantity = 1),
    unit_price                REAL NOT NULL,
    revenue                   REAL NOT NULL,
    gross_value               REAL NOT NULL,
    is_free_shipping          INTEGER NOT NULL CHECK (is_free_shipping IN (0, 1)),
    is_shipping_limit_outlier INTEGER NOT NULL CHECK (is_shipping_limit_outlier IN (0, 1)),
    PRIMARY KEY (order_id, order_item_id),
    FOREIGN KEY (order_id) REFERENCES orders (order_id),
    FOREIGN KEY (product_id) REFERENCES products (product_id),
    FOREIGN KEY (seller_id) REFERENCES sellers (seller_id)
);

CREATE TABLE IF NOT EXISTS payments (
    order_id             TEXT NOT NULL,
    payment_sequential   INTEGER NOT NULL,
    payment_type         TEXT NOT NULL,
    payment_installments INTEGER NOT NULL,
    payment_value        REAL NOT NULL,
    is_payment_anomaly   INTEGER NOT NULL CHECK (is_payment_anomaly IN (0, 1)),
    PRIMARY KEY (order_id, payment_sequential),
    FOREIGN KEY (order_id) REFERENCES orders (order_id)
);

CREATE TABLE IF NOT EXISTS reviews (
    review_id               TEXT NOT NULL,
    order_id                TEXT NOT NULL,
    review_score            INTEGER NOT NULL CHECK (review_score BETWEEN 1 AND 5),
    review_comment_title    TEXT,
    review_comment_message  TEXT,
    review_creation_date    TEXT NOT NULL,
    review_answer_timestamp TEXT NOT NULL,
    is_duplicate_review_id  INTEGER NOT NULL CHECK (is_duplicate_review_id IN (0, 1)),
    is_duplicate_order_id   INTEGER NOT NULL CHECK (is_duplicate_order_id IN (0, 1)),
    FOREIGN KEY (order_id) REFERENCES orders (order_id)
);

CREATE TABLE IF NOT EXISTS geolocation_zip (
    geolocation_zip_code_prefix TEXT PRIMARY KEY,       -- Zero-padded 5-char CEP prefix
    geolocation_lat             REAL NOT NULL,          -- Median lat within Brazil bounds
    geolocation_lng             REAL NOT NULL,          -- Median lng within Brazil bounds
    geolocation_city            TEXT NOT NULL,
    geolocation_state           TEXT NOT NULL,
    sample_points               INTEGER NOT NULL
);

-- -----------------------------------------------------------------------------
-- Primary Analytics Fact Table (Delivered Order-Items, Enriched for BI & KPIs)
-- -----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS retail_transactions (
    transaction_line_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id                      TEXT    NOT NULL,
    order_item_id                 INTEGER NOT NULL,
    order_date                    TEXT    NOT NULL,     -- ISO-8601 purchase timestamp
    order_date_only               TEXT    NOT NULL,     -- YYYY-MM-DD
    order_year                    INTEGER NOT NULL,
    order_month                   INTEGER NOT NULL CHECK (order_month BETWEEN 1 AND 12),
    order_quarter                 INTEGER NOT NULL CHECK (order_quarter BETWEEN 1 AND 4),
    year_month                    TEXT    NOT NULL,     -- YYYY-MM
    year_quarter                  TEXT    NOT NULL,     -- YYYYQ#
    order_status                  TEXT    NOT NULL CHECK (order_status = 'delivered'),
    customer_unique_id            TEXT    NOT NULL,     -- Person-level customer ID
    customer_id                   TEXT    NOT NULL,     -- Order-level customer token
    product_id                    TEXT    NOT NULL,
    category                      TEXT    NOT NULL,     -- English category ('unknown' if null)
    category_pt                   TEXT,
    seller_id                     TEXT    NOT NULL,
    quantity                      INTEGER NOT NULL CHECK (quantity = 1),
    unit_price                    REAL    NOT NULL CHECK (unit_price >= 0),
    revenue                       REAL    NOT NULL CHECK (revenue >= 0),
    freight_value                 REAL    NOT NULL CHECK (freight_value >= 0),
    gross_value                   REAL    NOT NULL CHECK (gross_value >= 0),
    customer_city                 TEXT    NOT NULL,
    customer_state                TEXT    NOT NULL,
    customer_region               TEXT    NOT NULL,
    customer_zip_code_prefix      TEXT    NOT NULL,
    seller_city                   TEXT    NOT NULL,
    seller_state                  TEXT    NOT NULL,
    seller_region                 TEXT    NOT NULL,
    seller_zip_code_prefix        TEXT    NOT NULL,
    shipping_limit_date           TEXT,
    order_approved_at             TEXT,
    order_delivered_carrier_date  TEXT,
    order_delivered_customer_date TEXT,
    order_estimated_delivery_date TEXT,
    is_missing_category_raw       INTEGER NOT NULL CHECK (is_missing_category_raw IN (0, 1)),
    is_free_shipping              INTEGER NOT NULL CHECK (is_free_shipping IN (0, 1)),
    is_partial_month              INTEGER NOT NULL CHECK (is_partial_month IN (0, 1)),
    is_date_anomaly               INTEGER NOT NULL CHECK (is_date_anomaly IN (0, 1)),
    UNIQUE (order_id, order_item_id)
);

-- Indexes supporting fast KPI aggregations, joins, and Power BI extraction
CREATE INDEX IF NOT EXISTS idx_orders_status         ON orders (order_status);
CREATE INDEX IF NOT EXISTS idx_orders_customer       ON orders (customer_id);
CREATE INDEX IF NOT EXISTS idx_items_product         ON order_items (product_id);
CREATE INDEX IF NOT EXISTS idx_items_seller          ON order_items (seller_id);
CREATE INDEX IF NOT EXISTS idx_customers_unique      ON customers (customer_unique_id);
CREATE INDEX IF NOT EXISTS idx_payments_order        ON payments (order_id);
CREATE INDEX IF NOT EXISTS idx_reviews_order         ON reviews (order_id);

CREATE INDEX IF NOT EXISTS idx_tx_order_id           ON retail_transactions (order_id);
CREATE INDEX IF NOT EXISTS idx_tx_order_date         ON retail_transactions (order_date_only);
CREATE INDEX IF NOT EXISTS idx_tx_year_month         ON retail_transactions (year_month);
CREATE INDEX IF NOT EXISTS idx_tx_year_quarter       ON retail_transactions (year_quarter);
CREATE INDEX IF NOT EXISTS idx_tx_customer_unique_id ON retail_transactions (customer_unique_id);
CREATE INDEX IF NOT EXISTS idx_tx_product_id         ON retail_transactions (product_id);
CREATE INDEX IF NOT EXISTS idx_tx_category           ON retail_transactions (category);
CREATE INDEX IF NOT EXISTS idx_tx_customer_region    ON retail_transactions (customer_region);
CREATE INDEX IF NOT EXISTS idx_tx_customer_state     ON retail_transactions (customer_state);
