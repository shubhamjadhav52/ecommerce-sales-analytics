USE ecommerce_analytics;

-- data checks
SELECT 'duplicate customers' AS check_name, COUNT(*) - COUNT(DISTINCT customer_id) AS total FROM customers
UNION ALL
SELECT 'duplicate products', COUNT(*) - COUNT(DISTINCT product_id) FROM products
UNION ALL
SELECT 'duplicate orders', COUNT(*) - COUNT(DISTINCT order_id) FROM orders
UNION ALL
SELECT 'duplicate order items', COUNT(*) - COUNT(DISTINCT order_item_id) FROM order_items
UNION ALL
SELECT 'missing gender', SUM(gender IS NULL) FROM customers
UNION ALL
SELECT 'missing age', SUM(age IS NULL) FROM customers
UNION ALL
SELECT 'missing city', SUM(city IS NULL) FROM customers
UNION ALL
SELECT 'missing payment method', SUM(payment_method IS NULL) FROM orders
UNION ALL
SELECT 'missing delivery days (delivered)', SUM(delivery_days IS NULL) FROM orders WHERE order_status = 'Delivered'
UNION ALL
SELECT 'missing rating (delivered)', SUM(rating IS NULL) FROM orders WHERE order_status = 'Delivered'
UNION ALL
SELECT 'missing cost price', SUM(cost_price IS NULL) FROM products
UNION ALL
SELECT 'bad quantity or price', COUNT(*) FROM order_items WHERE quantity <= 0 OR unit_price <= 0
UNION ALL
SELECT 'bad discount', COUNT(*) FROM order_items WHERE discount_percent < 0 OR discount_percent > 100
UNION ALL
SELECT 'orders without customer', COUNT(*) FROM orders o
  LEFT JOIN customers c ON o.customer_id = c.customer_id WHERE c.customer_id IS NULL
UNION ALL
SELECT 'items without order', COUNT(*) FROM order_items i
  LEFT JOIN orders o ON i.order_id = o.order_id WHERE o.order_id IS NULL
UNION ALL
SELECT 'items without product', COUNT(*) FROM order_items i
  LEFT JOIN products p ON i.product_id = p.product_id WHERE p.product_id IS NULL
UNION ALL
SELECT 'order before signup', COUNT(*) FROM orders o
  JOIN customers c ON o.customer_id = c.customer_id WHERE o.order_date < c.signup_date;



  -- fix data types
ALTER TABLE customers
  MODIFY customer_id VARCHAR(20) NOT NULL,
  MODIFY signup_date DATE,
  ADD PRIMARY KEY (customer_id);

ALTER TABLE products
  MODIFY product_id VARCHAR(20) NOT NULL,
  MODIFY cost_price DECIMAL(10,2),
  ADD PRIMARY KEY (product_id);

ALTER TABLE orders
  MODIFY order_id VARCHAR(20) NOT NULL,
  MODIFY customer_id VARCHAR(20) NOT NULL,
  MODIFY order_date DATE,
  MODIFY delivery_days INT,
  ADD PRIMARY KEY (order_id),
  ADD FOREIGN KEY (customer_id) REFERENCES customers(customer_id);

ALTER TABLE order_items
  MODIFY order_id VARCHAR(20) NOT NULL,
  MODIFY product_id VARCHAR(20) NOT NULL,
  ADD PRIMARY KEY (order_item_id),
  ADD FOREIGN KEY (order_id) REFERENCES orders(order_id),
  ADD FOREIGN KEY (product_id) REFERENCES products(product_id);