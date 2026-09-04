-- olist schema + sanity check queries

CREATE TABLE IF NOT EXISTS olist_customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    customer_unique_id VARCHAR(50),
    customer_zip_code_prefix INTEGER,
    customer_city VARCHAR(100),
    customer_state VARCHAR(10)
);

-- source data: same zip can have multiple lat/lng rows
CREATE TABLE IF NOT EXISTS olist_geolocation (
    geolocation_zip_code_prefix INTEGER,
    geolocation_lat DOUBLE PRECISION,
    geolocation_lng DOUBLE PRECISION,
    geolocation_city VARCHAR(100),
    geolocation_state VARCHAR(10)
);

-- stops exact dupes but keeps different coords for same zip
CREATE UNIQUE INDEX IF NOT EXISTS idx_geolocation_unique_row
ON olist_geolocation (
    geolocation_zip_code_prefix,
    geolocation_lat,
    geolocation_lng,
    geolocation_city,
    geolocation_state
);

CREATE TABLE IF NOT EXISTS olist_orders (
    order_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50),
    order_status VARCHAR(30),
    order_purchase_timestamp TIMESTAMP,
    order_approved_at TIMESTAMP,
    order_delivered_carrier_date TIMESTAMP,
    order_delivered_customer_date TIMESTAMP,
    order_estimated_delivery_date TIMESTAMP,

    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id)
        REFERENCES olist_customers(customer_id)
);

-- order_id alone isn't unique here, order can have multiple items
CREATE TABLE IF NOT EXISTS olist_order_items (
    order_id VARCHAR(50),
    order_item_id INTEGER,
    product_id VARCHAR(50),
    seller_id VARCHAR(50),
    shipping_limit_date TIMESTAMP,
    price NUMERIC(12,2),
    freight_value NUMERIC(12,2),

    PRIMARY KEY (order_id, order_item_id)
);

-- source data: order can have multiple payments, payment_sequential numbers them
CREATE TABLE IF NOT EXISTS olist_order_payments (
    order_id VARCHAR(50),
    payment_sequential INTEGER,
    payment_type VARCHAR(30),
    payment_installments INTEGER,
    payment_value NUMERIC(12,2),

    PRIMARY KEY (order_id, payment_sequential)
);

CREATE TABLE IF NOT EXISTS olist_order_reviews (
    review_id VARCHAR(50),
    order_id VARCHAR(50),
    review_score INTEGER,
    review_comment_title TEXT,
    review_comment_message TEXT,
    review_creation_date TIMESTAMP,
    review_answer_timestamp TIMESTAMP
);

-- review_id isn't unique in the raw csv, so index on the full row instead
CREATE UNIQUE INDEX IF NOT EXISTS idx_reviews_unique_row
ON olist_order_reviews (
    review_id,
    order_id,
    review_score,
    review_comment_title,
    review_comment_message,
    review_creation_date,
    review_answer_timestamp
);

CREATE TABLE IF NOT EXISTS olist_products (
    product_id VARCHAR(50) PRIMARY KEY,
    product_category_name VARCHAR(150),
    product_name_length INTEGER,
    product_description_length INTEGER,
    product_photos_qty INTEGER,
    product_weight_g NUMERIC(12,2),
    product_length_cm NUMERIC(12,2),
    product_height_cm NUMERIC(12,2),
    product_width_cm NUMERIC(12,2)
);

CREATE TABLE IF NOT EXISTS olist_sellers (
    seller_id VARCHAR(50) PRIMARY KEY,
    seller_zip_code_prefix INTEGER,
    seller_city VARCHAR(100),
    seller_state VARCHAR(10)
);

CREATE TABLE IF NOT EXISTS product_category_name_translation (
    product_category_name VARCHAR(150) PRIMARY KEY,
    product_category_name_english VARCHAR(150)
);


-- row counts per table after a load

SELECT 'olist_customers' AS table_name, COUNT(*) AS row_count
FROM olist_customers

UNION ALL

SELECT 'olist_geolocation', COUNT(*)
FROM olist_geolocation

UNION ALL

SELECT 'olist_order_items', COUNT(*)
FROM olist_order_items

UNION ALL

SELECT 'olist_order_payments', COUNT(*)
FROM olist_order_payments

UNION ALL

SELECT 'olist_order_reviews', COUNT(*)
FROM olist_order_reviews

UNION ALL

SELECT 'olist_orders', COUNT(*)
FROM olist_orders

UNION ALL

SELECT 'olist_products', COUNT(*)
FROM olist_products

UNION ALL

SELECT 'olist_sellers', COUNT(*)
FROM olist_sellers

UNION ALL

SELECT 'product_category_name_translation', COUNT(*)
FROM product_category_name_translation

ORDER BY table_name;


-- checks on the columns that should be unique

SELECT customer_id, COUNT(*)
FROM olist_customers
GROUP BY customer_id
HAVING COUNT(*) > 1;

SELECT order_id, COUNT(*)
FROM olist_orders
GROUP BY order_id
HAVING COUNT(*) > 1;

SELECT order_id, order_item_id, COUNT(*)
FROM olist_order_items
GROUP BY order_id, order_item_id
HAVING COUNT(*) > 1;

SELECT order_id, payment_sequential, COUNT(*)
FROM olist_order_payments
GROUP BY order_id, payment_sequential
HAVING COUNT(*) > 1;

-- review_id can legitimately repeat 
SELECT review_id, COUNT(*)
FROM olist_order_reviews
GROUP BY review_id
HAVING COUNT(*) > 1;

SELECT product_id, COUNT(*)
FROM olist_products
GROUP BY product_id
HAVING COUNT(*) > 1;

SELECT seller_id, COUNT(*)
FROM olist_sellers
GROUP BY seller_id
HAVING COUNT(*) > 1;


-- fk / referential integrity checks

SELECT COUNT(*) AS orders_without_customer
FROM olist_orders o
LEFT JOIN olist_customers c
    ON o.customer_id = c.customer_id
WHERE o.customer_id IS NOT NULL
  AND c.customer_id IS NULL;

SELECT COUNT(*) AS order_items_without_order
FROM olist_order_items oi
LEFT JOIN olist_orders o
    ON oi.order_id = o.order_id
WHERE oi.order_id IS NOT NULL
  AND o.order_id IS NULL;

SELECT COUNT(*) AS order_items_without_product
FROM olist_order_items oi
LEFT JOIN olist_products p
    ON oi.product_id = p.product_id
WHERE oi.product_id IS NOT NULL
  AND p.product_id IS NULL;

SELECT COUNT(*) AS order_items_without_seller
FROM olist_order_items oi
LEFT JOIN olist_sellers s
    ON oi.seller_id = s.seller_id
WHERE oi.seller_id IS NOT NULL
  AND s.seller_id IS NULL;

SELECT COUNT(*) AS payments_without_order
FROM olist_order_payments p
LEFT JOIN olist_orders o
    ON p.order_id = o.order_id
WHERE p.order_id IS NOT NULL
  AND o.order_id IS NULL;

SELECT COUNT(*) AS reviews_without_order
FROM olist_order_reviews r
LEFT JOIN olist_orders o
    ON r.order_id = o.order_id
WHERE r.order_id IS NOT NULL
  AND o.order_id IS NULL;


-- some product categories don't have an english translation, keeping them anyway

SELECT COUNT(*) AS untranslated_categories
FROM olist_products p
LEFT JOIN product_category_name_translation t
    ON p.product_category_name = t.product_category_name
WHERE p.product_category_name IS NOT NULL
  AND t.product_category_name IS NULL;

SELECT
    p.product_category_name,
    COUNT(*) AS product_count
FROM olist_products p
LEFT JOIN product_category_name_translation t
    ON p.product_category_name = t.product_category_name
WHERE p.product_category_name IS NOT NULL
  AND t.product_category_name IS NULL
GROUP BY p.product_category_name
ORDER BY product_count DESC;


-- order lifecycle should move forward: purchase -> approved -> carrier -> delivered

SELECT COUNT(*) AS invalid_order_dates
FROM olist_orders
WHERE
    (
        order_approved_at IS NOT NULL
        AND order_approved_at < order_purchase_timestamp
    )
    OR
    (
        order_delivered_carrier_date IS NOT NULL
        AND order_delivered_carrier_date < order_purchase_timestamp
    )
    OR
    (
        order_delivered_customer_date IS NOT NULL
        AND order_delivered_customer_date < order_purchase_timestamp
    )
    OR
    (
        order_estimated_delivery_date IS NOT NULL
        AND order_estimated_delivery_date < order_purchase_timestamp
    );

SELECT
    COUNT(*) FILTER (
        WHERE order_approved_at IS NOT NULL
          AND order_approved_at < order_purchase_timestamp
    ) AS approval_before_purchase,

    COUNT(*) FILTER (
        WHERE order_delivered_carrier_date IS NOT NULL
          AND order_delivered_carrier_date < order_purchase_timestamp
    ) AS carrier_before_purchase,

    COUNT(*) FILTER (
        WHERE order_delivered_customer_date IS NOT NULL
          AND order_delivered_customer_date < order_purchase_timestamp
    ) AS delivery_before_purchase,

    COUNT(*) FILTER (
        WHERE order_estimated_delivery_date IS NOT NULL
          AND order_estimated_delivery_date < order_purchase_timestamp
    ) AS estimated_before_purchase
FROM olist_orders;

-- pull actual rows where carrier date is before purchase date 
SELECT
    order_id,
    order_status,
    order_purchase_timestamp,
    order_delivered_carrier_date,
    order_delivered_customer_date
FROM olist_orders
WHERE order_delivered_carrier_date < order_purchase_timestamp
ORDER BY order_purchase_timestamp
LIMIT 20;


-- status vs expected timestamps

SELECT COUNT(*) AS delivered_orders_missing_delivery_date
FROM olist_orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NULL;

SELECT
    order_id,
    order_status,
    order_purchase_timestamp,
    order_approved_at,
    order_delivered_carrier_date,
    order_delivered_customer_date,
    order_estimated_delivery_date
FROM olist_orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NULL;

SELECT COUNT(*) AS shipped_orders_missing_carrier_date
FROM olist_orders
WHERE order_status = 'shipped'
  AND order_delivered_carrier_date IS NULL;

-- canceled orders shouldn't really have a delivery date
SELECT COUNT(*) AS canceled_orders_with_delivery_date
FROM olist_orders
WHERE order_status = 'canceled'
  AND order_delivered_customer_date IS NOT NULL;

SELECT
    order_id,
    order_status,
    order_purchase_timestamp,
    order_approved_at,
    order_delivered_carrier_date,
    order_delivered_customer_date,
    order_estimated_delivery_date
FROM olist_orders
WHERE order_status = 'canceled'
  AND order_delivered_customer_date IS NOT NULL;

SELECT COUNT(*) AS delivered_orders_missing_carrier_date
FROM olist_orders
WHERE order_status = 'delivered'
  AND order_delivered_carrier_date IS NULL;

SELECT COUNT(*) AS delivered_orders_missing_approval_date
FROM olist_orders
WHERE order_status = 'delivered'
  AND order_approved_at IS NULL;


SELECT
    COUNT(*) FILTER (
        WHERE order_id IS NULL
    ) AS missing_order_id,

    COUNT(*) FILTER (
        WHERE customer_id IS NULL
    ) AS missing_customer_id,

    COUNT(*) FILTER (
        WHERE order_status IS NULL
    ) AS missing_order_status,

    COUNT(*) AS total_orders
FROM olist_orders;


-- just to confirm PK/FK/unique constraints actually got created
SELECT
    tc.table_name,
    tc.constraint_name,
    tc.constraint_type
FROM information_schema.table_constraints tc
WHERE tc.table_schema = 'public'
ORDER BY tc.table_name, tc.constraint_type;