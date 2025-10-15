-- View all customer versions with their active periods
SELECT 
    customer_id,
    name,
    city,
    start_date,
    end_date,
    CASE 
        WHEN end_date = '9999-12-31 23:59:59' THEN 'Current'
        ELSE 'Historical'
    END as status
FROM dim_customers
ORDER BY customer_id, start_date;