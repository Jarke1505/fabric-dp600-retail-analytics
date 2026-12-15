-- 1. Fact row count and foreign key integrity check
SELECT
    COUNT(*) AS fact_rows,
    COUNT(*) FILTER (
        WHERE customer_sk IS NULL OR product_sk IS NULL OR date_key IS NULL
    ) AS null_keys
FROM delta_scan('data/gold/FactOrders');

-- 2. Revenue and order count by Finnish city
SELECT
    c.city,
    c.region,
    COUNT(DISTINCT f.order_id) AS orders_count,
    ROUND(SUM(f.line_total), 2) AS revenue
FROM delta_scan('data/gold/FactOrders') f
JOIN delta_scan('data/gold/DimCustomer') c
    ON f.customer_sk = c.customer_sk
GROUP BY 1, 2
ORDER BY revenue DESC;

-- 3. Quantity sold and revenue by product category
SELECT
    p.category,
    SUM(f.quantity) AS units_sold,
    ROUND(SUM(f.line_total), 2) AS revenue
FROM delta_scan('data/gold/FactOrders') f
JOIN delta_scan('data/gold/DimProduct') p
    ON f.product_sk = p.product_sk
GROUP BY 1
ORDER BY revenue DESC;

-- 4. Surrogate key uniqueness check in dimensions
SELECT
    'DimCustomer' AS dimension_name,
    COUNT(*) AS total_rows,
    COUNT(DISTINCT customer_sk) AS distinct_keys
FROM delta_scan('data/gold/DimCustomer')
UNION ALL
SELECT
    'DimProduct' AS dimension_name,
    COUNT(*) AS total_rows,
    COUNT(DISTINCT product_sk) AS distinct_keys
FROM delta_scan('data/gold/DimProduct');

-- 5. Non-positive values check in FactOrders
SELECT
    COUNT(*) FILTER (WHERE quantity <= 0) AS non_positive_quantity,
    COUNT(*) FILTER (WHERE unit_price <= 0) AS non_positive_unit_price,
    COUNT(*) FILTER (WHERE line_total <= 0) AS non_positive_line_total
FROM delta_scan('data/gold/FactOrders');

-- 6. Revenue and orders by delivery status
SELECT
    delivery_status,
    COUNT(DISTINCT order_id) AS orders_count,
    ROUND(SUM(line_total), 2) AS revenue
FROM delta_scan('data/gold/FactOrders')
GROUP BY 1
ORDER BY revenue DESC;
