SELECT 
    customer_id,
    name,
    COUNT(DISTINCT city) as number_of_cities
FROM dim_customers
GROUP BY customer_id, name;

SELECT 
    dc.city,
    SUM(fo.amount) as total_amount
FROM fact_orders fo
JOIN dim_customers dc ON fo.customer_id = dc.customer_id 
    AND fo.order_date >= dc.start_date 
    AND fo.order_date < dc.end_date
GROUP BY dc.city
ORDER BY total_amount DESC;

SELECT 
    SUM(dp.price - fo.amount) as total_difference
FROM fact_orders fo
JOIN dim_products dp ON fo.product_id = dp.product_id 
    AND fo.order_date >= dp.start_date 
    AND fo.order_date < dp.end_date;

SELECT 
    fo.order_id,
    fo.order_date,
    dc.city as customer_city,
    dp.name as product_name,
    dp.price as product_price,
    fo.amount
FROM fact_orders fo
JOIN dim_customers dc ON fo.customer_id = dc.customer_id 
    AND fo.order_date >= dc.start_date 
    AND fo.order_date < dc.end_date
JOIN dim_products dp ON fo.product_id = dp.product_id 
    AND fo.order_date >= dp.start_date 
    AND fo.order_date < dp.end_date
WHERE fo.customer_id = 'C1'
ORDER BY fo.order_date;