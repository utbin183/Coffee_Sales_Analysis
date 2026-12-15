-- Coffee Sales Analysis | PostgreSQL | read-only
-- Each -- name: marker identifies an independent query for the Python runner.
-- Run any SELECT separately in pgAdmin Query Tool.

-- name: kpi_summary
SELECT COUNT(DISTINCT transaction_id) AS transactions,
       SUM(transaction_qty) AS quantity, SUM(revenue) AS revenue,
       SUM(revenue)/NULLIF(COUNT(DISTINCT transaction_id),0) AS avg_transaction_value,
       SUM(transaction_qty)::numeric/NULLIF(COUNT(DISTINCT transaction_id),0) AS avg_quantity,
       SUM(revenue)/NULLIF(SUM(transaction_qty),0) AS avg_selling_price,
       COUNT(DISTINCT transaction_date) AS selling_days,
       MAX(transaction_date)-MIN(transaction_date)+1 AS calendar_days,
       SUM(revenue)/NULLIF(COUNT(DISTINCT transaction_date),0) AS avg_daily_revenue,
       COUNT(DISTINCT transaction_id)::numeric/NULLIF(MAX(transaction_date)-MIN(transaction_date)+1,0) AS avg_daily_transactions,
       COUNT(DISTINCT store_id) AS stores, COUNT(DISTINCT product_id) AS products
FROM coffee_sales.v_sales;

-- name: monthly_sales
-- BQ01 and BQ08: symmetric decomposition allocates the interaction equally.
WITH monthly AS (
 SELECT TO_CHAR(transaction_date,'YYYY-MM') AS month,
        COUNT(DISTINCT transaction_id) AS transactions,
        SUM(transaction_qty) AS quantity, SUM(revenue) AS revenue,
        SUM(revenue)/NULLIF(COUNT(DISTINCT transaction_id),0) AS avg_transaction_value
 FROM coffee_sales.v_sales GROUP BY 1
), previous AS (
 SELECT *, LAG(revenue) OVER (ORDER BY month) AS prev_revenue,
        LAG(transactions) OVER (ORDER BY month) AS prev_transactions,
        LAG(avg_transaction_value) OVER (ORDER BY month) AS prev_avg
 FROM monthly
)
SELECT month, transactions, quantity, revenue, avg_transaction_value,
       100*(revenue-prev_revenue)/NULLIF(prev_revenue,0) AS growth_pct,
       revenue-prev_revenue AS revenue_change,
       (transactions-prev_transactions)*(avg_transaction_value+prev_avg)/2 AS transaction_effect,
       (avg_transaction_value-prev_avg)*(transactions+prev_transactions)/2 AS value_effect
FROM previous ORDER BY month;

-- name: product_sales
-- BQ02/BQ05: sort by quantity; use product_id to break ties deterministically.
SELECT product_id, product_detail, product_category, product_type,
       COUNT(DISTINCT transaction_id) AS transactions, SUM(transaction_qty) AS quantity,
       SUM(revenue) AS revenue,
       100*SUM(revenue)/NULLIF(SUM(SUM(revenue)) OVER (),0) AS revenue_share_pct
FROM coffee_sales.v_sales GROUP BY 1,2,3,4 ORDER BY quantity DESC, product_id;

-- name: store_sales
-- BQ04: revenue is not profit or productivity. JOIN is defined in v_sales.
SELECT store_id, store_location, COUNT(DISTINCT transaction_id) AS transactions,
       SUM(transaction_qty) AS quantity, SUM(revenue) AS revenue,
       SUM(revenue)/NULLIF(COUNT(DISTINCT transaction_id),0) AS avg_transaction_value,
       100*SUM(revenue)/NULLIF(SUM(SUM(revenue)) OVER (),0) AS revenue_share_pct
FROM coffee_sales.v_sales GROUP BY 1,2 ORDER BY revenue DESC, store_id;

-- name: hourly_sales
-- BQ03: transaction counts, not foot traffic.
SELECT EXTRACT(HOUR FROM transaction_time)::integer AS hour,
       COUNT(DISTINCT transaction_id) AS transactions, SUM(transaction_qty) AS quantity,
       SUM(revenue) AS revenue
FROM coffee_sales.v_sales GROUP BY 1 ORDER BY 1;

-- name: daypart_sales
-- BQ06: explicit windows; compare individual hours before operational decisions.
WITH labeled AS (
 SELECT *, CASE WHEN EXTRACT(HOUR FROM transaction_time)<6 THEN 'Early (00-05)'
 WHEN EXTRACT(HOUR FROM transaction_time)<12 THEN 'Morning (06-11)'
 WHEN EXTRACT(HOUR FROM transaction_time)<17 THEN 'Afternoon (12-16)'
 ELSE 'Evening (17-23)' END AS daypart
 FROM coffee_sales.v_sales
)
SELECT daypart, COUNT(DISTINCT transaction_id) AS transactions,
       SUM(transaction_qty) AS quantity, SUM(revenue) AS revenue,
       COUNT(DISTINCT EXTRACT(HOUR FROM transaction_time)) AS observed_hours
FROM labeled GROUP BY 1 ORDER BY 1;

-- name: monthly_store_sales
-- BQ07: average value per recorded transaction ID.
SELECT TO_CHAR(transaction_date,'YYYY-MM') AS month, store_id, store_location,
       COUNT(DISTINCT transaction_id) AS transactions, SUM(transaction_qty) AS quantity,
       SUM(revenue) AS revenue,
       SUM(revenue)/NULLIF(COUNT(DISTINCT transaction_id),0) AS avg_transaction_value
FROM coffee_sales.v_sales GROUP BY 1,2,3 ORDER BY 1,2;

-- name: category_sales
SELECT product_category, COUNT(DISTINCT transaction_id) AS transactions,
       SUM(transaction_qty) AS quantity, SUM(revenue) AS revenue,
       100*SUM(revenue)/NULLIF(SUM(SUM(revenue)) OVER (),0) AS revenue_share_pct
FROM coffee_sales.v_sales GROUP BY 1 ORDER BY revenue DESC, product_category;

-- name: weekday_sales
-- ISO weekday: Monday=1. Normalize by actual number of observed dates.
SELECT EXTRACT(ISODOW FROM transaction_date)::integer AS weekday,
       COUNT(DISTINCT transaction_id) AS transactions, SUM(transaction_qty) AS quantity,
       SUM(revenue) AS revenue, COUNT(DISTINCT transaction_date) AS selling_days,
       SUM(revenue)/NULLIF(COUNT(DISTINCT transaction_date),0) AS avg_daily_revenue
FROM coffee_sales.v_sales GROUP BY 1 ORDER BY 1;

-- name: hourly_store_sales
SELECT store_id, store_location, EXTRACT(HOUR FROM transaction_time)::integer AS hour,
       COUNT(DISTINCT transaction_id) AS transactions, SUM(transaction_qty) AS quantity,
       SUM(revenue) AS revenue
FROM coffee_sales.v_sales GROUP BY 1,2,3 ORDER BY 1,3;
