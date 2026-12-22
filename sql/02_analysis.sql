USE ecommerce_analytics;

-- delivered items with sales and profit
CREATE OR REPLACE VIEW sales AS
SELECT o.order_id, o.customer_id, o.order_date, p.product_id, p.product_name,
       p.category, i.quantity,
       i.quantity * i.unit_price * (1 - i.discount_percent / 100) AS net_sales,
       i.quantity * i.unit_price * (1 - i.discount_percent / 100)
         - i.quantity * p.cost_price AS profit
FROM order_items i
JOIN orders o ON i.order_id = o.order_id
JOIN products p ON i.product_id = p.product_id
WHERE o.order_status = 'Delivered';

-- overall numbers
SELECT ROUND(SUM(net_sales)) AS net_sales,
       ROUND(SUM(profit)) AS profit,
       ROUND(SUM(profit) / SUM(net_sales) * 100, 1) AS margin_pct,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(net_sales) / COUNT(DISTINCT order_id)) AS avg_order_value
FROM sales;

-- monthly sales and growth
WITH monthly AS (
  SELECT DATE_FORMAT(order_date, '%Y-%m') AS order_month, SUM(net_sales) AS total
  FROM sales
  GROUP BY order_month
)
SELECT order_month, ROUND(total) AS net_sales,
       ROUND((total / LAG(total) OVER (ORDER BY order_month) - 1) * 100, 1) AS growth_pct
FROM monthly;

-- category wise
SELECT category, ROUND(SUM(net_sales)) AS net_sales, ROUND(SUM(profit)) AS profit,
       ROUND(SUM(profit) / SUM(net_sales) * 100, 1) AS margin_pct
FROM sales
GROUP BY category
ORDER BY net_sales DESC;

-- top 10 products
SELECT product_name, SUM(quantity) AS units, ROUND(SUM(net_sales)) AS net_sales
FROM sales
GROUP BY product_id, product_name
ORDER BY SUM(net_sales) DESC
LIMIT 10;

-- repeat customers
SELECT COUNT(*) AS customers,
       SUM(order_count > 1) AS repeat_customers,
       ROUND(SUM(order_count > 1) / COUNT(*) * 100, 1) AS repeat_pct
FROM (
  SELECT customer_id, COUNT(DISTINCT order_id) AS order_count
  FROM sales
  GROUP BY customer_id
) t;