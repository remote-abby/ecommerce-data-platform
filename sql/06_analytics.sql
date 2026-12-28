-- Merchandise sales: aggregate order-line fact only.
CREATE OR REPLACE VIEW analytics.product_sales_summary AS
SELECT product_sk,
       SUM(quantity) AS units_sold,
       SUM(gross_line_amount) AS merchandise_sales
FROM warehouse.fact_order_items
GROUP BY product_sk;

-- Payment collection metrics: aggregate payment fact independently.
CREATE OR REPLACE VIEW analytics.payment_summary AS
SELECT payment_method_sk,
       payment_status,
       SUM(payment_amount) AS payment_amount,
       COUNT(*) AS payment_count
FROM warehouse.fact_payments
GROUP BY payment_method_sk, payment_status;
