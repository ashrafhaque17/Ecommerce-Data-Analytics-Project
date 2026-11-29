-- E-Commerce Sales & Customer Analytics | PostgreSQL
-- Load orders.csv, customers.csv and products.csv into matching tables.
-- 1. Overall KPI (exclude cancelled/returned orders from realized sales)
SELECT COUNT(DISTINCT order_id) AS total_orders,
       COUNT(DISTINCT customer_id) AS unique_customers,
       SUM(revenue) AS net_revenue,
       SUM(profit) AS net_profit,
       ROUND(SUM(profit)/NULLIF(SUM(revenue),0)*100,2) AS profit_margin_pct,
       ROUND(SUM(revenue)/NULLIF(COUNT(DISTINCT order_id),0),2) AS average_order_value
FROM orders
WHERE order_status = 'Delivered';

-- 2. Monthly revenue and profit trend
SELECT DATE_TRUNC('month', order_date)::date AS month,
       SUM(revenue) AS revenue, SUM(profit) AS profit
FROM orders WHERE order_status='Delivered'
GROUP BY 1 ORDER BY 1;

-- 3. Category performance
SELECT category, SUM(revenue) AS revenue, SUM(profit) AS profit,
       SUM(quantity) AS units_sold
FROM orders WHERE order_status='Delivered'
GROUP BY category ORDER BY revenue DESC;

-- 4. Top 10 products
SELECT product_name, SUM(revenue) AS revenue, SUM(profit) AS profit
FROM orders WHERE order_status='Delivered'
GROUP BY product_name ORDER BY revenue DESC LIMIT 10;

-- 5. Customer repeat-purchase analysis
WITH customer_orders AS (
  SELECT customer_id, COUNT(DISTINCT order_id) AS order_count,
         SUM(revenue) AS lifetime_revenue
  FROM orders WHERE order_status='Delivered' GROUP BY customer_id
)
SELECT CASE WHEN order_count=1 THEN 'One-time' ELSE 'Repeat' END AS customer_type,
       COUNT(*) AS customers, ROUND(AVG(lifetime_revenue),2) AS avg_lifetime_revenue
FROM customer_orders GROUP BY 1;

-- 6. Channel performance
SELECT sales_channel, COUNT(DISTINCT order_id) AS orders,
       SUM(revenue) AS revenue, SUM(profit) AS profit
FROM orders WHERE order_status='Delivered'
GROUP BY sales_channel ORDER BY revenue DESC;

-- 7. Return/cancellation rate by category
SELECT category,
       COUNT(DISTINCT CASE WHEN order_status IN ('Returned','Cancelled') THEN order_id END) AS issue_orders,
       COUNT(DISTINCT order_id) AS all_orders,
       ROUND(COUNT(DISTINCT CASE WHEN order_status IN ('Returned','Cancelled') THEN order_id END)::numeric
             / NULLIF(COUNT(DISTINCT order_id),0)*100,2) AS issue_rate_pct
FROM orders GROUP BY category ORDER BY issue_rate_pct DESC;