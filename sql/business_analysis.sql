-- olist business analysis queries

-- 1. quick overview numbers
SELECT
    (SELECT COUNT(*) FROM olist_orders) AS total_orders,
    (SELECT COUNT(*) FROM olist_customers) AS total_customers,
    (SELECT COUNT(*) FROM olist_products) AS total_products,
    (SELECT COUNT(*) FROM olist_sellers) AS total_sellers,
    (SELECT ROUND(SUM(payment_value), 2)
     FROM olist_order_payments) AS total_payment_value;


-- 2. orders by status
SELECT
    order_status,
    COUNT(*) AS order_count
FROM olist_orders
GROUP BY order_status
ORDER BY order_count DESC;


-- 3. order volume by month
SELECT
    DATE_TRUNC('month', order_purchase_timestamp) AS order_month,
    COUNT(*) AS total_orders
FROM olist_orders
GROUP BY order_month
ORDER BY order_month;


-- 4. sales by month
SELECT
    DATE_TRUNC('month', o.order_purchase_timestamp) AS order_month,
    ROUND(SUM(p.payment_value), 2) AS total_sales
FROM olist_orders o
JOIN olist_order_payments p
    ON o.order_id = p.order_id
GROUP BY order_month
ORDER BY order_month;


-- 5. top categories by sales, price + freight combined
SELECT
    COALESCE(
        t.product_category_name_english,
        p.product_category_name
    ) AS category,
    ROUND(SUM(oi.price + oi.freight_value), 2) AS total_sales
FROM olist_order_items oi
JOIN olist_products p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_name_translation t
    ON p.product_category_name = t.product_category_name
GROUP BY category
ORDER BY total_sales DESC
LIMIT 10;


-- 6. top individual products by sales
SELECT
    oi.product_id,
    COALESCE(
        t.product_category_name_english,
        p.product_category_name
    ) AS category,
    ROUND(SUM(oi.price), 2) AS product_sales,
    COUNT(*) AS units_sold
FROM olist_order_items oi
JOIN olist_products p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_name_translation t
    ON p.product_category_name = t.product_category_name
GROUP BY
    oi.product_id,
    category
ORDER BY product_sales DESC
LIMIT 10;


-- 7. top sellers by sales (just id, could join olist_sellers for city/state)
SELECT
    seller_id,
    ROUND(SUM(price), 2) AS total_sales,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(*) AS items_sold
FROM olist_order_items
GROUP BY seller_id
ORDER BY total_sales DESC
LIMIT 10;


-- 8. average order value
SELECT
    ROUND(
        SUM(payment_value) / COUNT(DISTINCT order_id),
        2
    ) AS average_order_value
FROM olist_order_payments;


-- 9. payment method breakdown
SELECT
    payment_type,
    COUNT(*) AS payment_count,
    ROUND(SUM(payment_value), 2) AS total_payment_value
FROM olist_order_payments
GROUP BY payment_type
ORDER BY total_payment_value DESC;


-- 10. installment usage
SELECT
    payment_installments,
    COUNT(*) AS payment_count,
    ROUND(SUM(payment_value), 2) AS total_value
FROM olist_order_payments
GROUP BY payment_installments
ORDER BY payment_installments;


-- 11. sales by customer state
SELECT
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(p.payment_value), 2) AS total_sales
FROM olist_customers c
JOIN olist_orders o
    ON c.customer_id = o.customer_id
JOIN olist_order_payments p
    ON o.order_id = p.order_id
GROUP BY c.customer_state
ORDER BY total_sales DESC;


-- 12. top cities by sales
SELECT
    c.customer_city,
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(p.payment_value), 2) AS total_sales
FROM olist_customers c
JOIN olist_orders o
    ON c.customer_id = o.customer_id
JOIN olist_order_payments p
    ON o.order_id = p.order_id
GROUP BY
    c.customer_city,
    c.customer_state
ORDER BY total_sales DESC
LIMIT 10;


-- 13. review score distribution
SELECT
    review_score,
    COUNT(*) AS review_count
FROM olist_order_reviews
GROUP BY review_score
ORDER BY review_score;


-- 14. average review score overall
SELECT
    ROUND(AVG(review_score), 2) AS average_review_score
FROM olist_order_reviews;


-- 15. rating by category, 10+ reviews only so it's not noisy
SELECT
    COALESCE(
        t.product_category_name_english,
        p.product_category_name
    ) AS category,
    ROUND(AVG(r.review_score), 2) AS average_rating,
    COUNT(*) AS review_count
FROM olist_order_reviews r
JOIN olist_order_items oi
    ON r.order_id = oi.order_id
JOIN olist_products p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_name_translation t
    ON p.product_category_name = t.product_category_name
GROUP BY category
HAVING COUNT(*) >= 10
ORDER BY average_rating DESC;


-- 16. avg delivery time (days) by month, purchase to customer delivery
SELECT
    DATE_TRUNC('month', order_purchase_timestamp) AS order_month,
    ROUND(
        AVG(
            EXTRACT(
                EPOCH FROM (
                    order_delivered_customer_date
                    - order_purchase_timestamp
                )
            ) / 86400
        ),
        2
    ) AS average_delivery_days
FROM olist_orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
GROUP BY order_month
ORDER BY order_month;


-- 17. on-time vs late delivery
SELECT
    CASE
        WHEN order_delivered_customer_date
             <= order_estimated_delivery_date
            THEN 'Delivered On Time'
        ELSE 'Delivered Late'
    END AS delivery_result,
    COUNT(*) AS order_count
FROM olist_orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL
GROUP BY delivery_result;


-- 18. freight cost by category
SELECT
    COALESCE(
        t.product_category_name_english,
        p.product_category_name
    ) AS category,
    ROUND(AVG(oi.freight_value), 2) AS average_freight,
    ROUND(SUM(oi.freight_value), 2) AS total_freight
FROM olist_order_items oi
JOIN olist_products p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_name_translation t
    ON p.product_category_name = t.product_category_name
GROUP BY category
ORDER BY total_freight DESC
LIMIT 10;


-- 19. category sales + unit volume
SELECT
    COALESCE(
        t.product_category_name_english,
        p.product_category_name
    ) AS category,
    COUNT(*) AS units_sold,
    ROUND(SUM(oi.price), 2) AS product_revenue,
    ROUND(AVG(oi.price), 2) AS average_item_price
FROM olist_order_items oi
JOIN olist_products p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_name_translation t
    ON p.product_category_name = t.product_category_name
GROUP BY category
ORDER BY product_revenue DESC
LIMIT 10;


-- 20. repeat vs one-time customers
-- using customer_unique_id here, not customer_id -- in this dataset
-- customer_id changes per order, customer_unique_id is the actual person
SELECT
    COUNT(*) FILTER (
        WHERE order_count > 1
    ) AS repeat_customers,

    COUNT(*) FILTER (
        WHERE order_count = 1
    ) AS one_time_customers,

    COUNT(*) AS total_customers
FROM (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS order_count
    FROM olist_customers c
    JOIN olist_orders o
        ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
) customer_orders;


-- 21. distribution of orders per customer
SELECT
    order_count,
    COUNT(*) AS number_of_customers
FROM (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS order_count
    FROM olist_customers c
    JOIN olist_orders o
        ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
) customer_orders
GROUP BY order_count
ORDER BY order_count;


-- 22. average order value by month
SELECT
    DATE_TRUNC('month', o.order_purchase_timestamp) AS order_month,
    ROUND(
        SUM(p.payment_value)
        / COUNT(DISTINCT o.order_id),
        2
    ) AS average_order_value
FROM olist_orders o
JOIN olist_order_payments p
    ON o.order_id = p.order_id
GROUP BY order_month
ORDER BY order_month;


-- 23. cancellation rate
SELECT
    COUNT(*) FILTER (
        WHERE order_status = 'canceled'
    ) AS canceled_orders,

    COUNT(*) AS total_orders,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE order_status = 'canceled'
        ) / COUNT(*),
        2
    ) AS cancellation_rate
FROM olist_orders;


-- 24. sales + avg order value by state
SELECT
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(p.payment_value), 2) AS total_sales,
    ROUND(
        SUM(p.payment_value)
        / COUNT(DISTINCT o.order_id),
        2
    ) AS average_order_value
FROM olist_customers c
JOIN olist_orders o
    ON c.customer_id = o.customer_id
JOIN olist_order_payments p
    ON o.order_id = p.order_id
GROUP BY c.customer_state
ORDER BY total_sales DESC;


-- 25. best/worst rated categories, stricter threshold (20+ reviews)
SELECT
    COALESCE(
        t.product_category_name_english,
        p.product_category_name
    ) AS category,
    ROUND(AVG(r.review_score), 2) AS average_rating,
    COUNT(*) AS review_count
FROM olist_order_reviews r
JOIN olist_order_items oi
    ON r.order_id = oi.order_id
JOIN olist_products p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_name_translation t
    ON p.product_category_name = t.product_category_name
GROUP BY category
HAVING COUNT(*) >= 20
ORDER BY average_rating DESC;