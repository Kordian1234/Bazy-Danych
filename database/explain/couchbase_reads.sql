SELECT
  oi.line_no,
  p.product_id,
  p.stock_keeping_unit,
  p.name,
  oi.quantity AS ordered_quantity,
  COALESCE(SUM(i.quantity), 0) AS total_stock
FROM `perf_bucket`.`shop`.`order_items` oi
JOIN `perf_bucket`.`shop`.`products` p ON p.product_id = oi.product_id
LEFT JOIN `perf_bucket`.`shop`.`inventory` i ON i.product_id = p.product_id
WHERE oi.order_id = 1
GROUP BY oi.line_no, p.product_id, p.stock_keeping_unit, p.name, oi.quantity
HAVING COALESCE(SUM(i.quantity), 0) < oi.quantity
ORDER BY oi.line_no;

SELECT DISTINCT
  p.product_id,
  p.stock_keeping_unit,
  p.name,
  p.base_price_cents,
  p.currency,
  p.active
FROM `perf_bucket`.`shop`.`products` p
JOIN `perf_bucket`.`shop`.`brands` b ON b.brand_id = p.brand_id
JOIN `perf_bucket`.`shop`.`inventory` i ON i.product_id = p.product_id
JOIN `perf_bucket`.`shop`.`warehouses` w ON w.warehouse_id = i.warehouse_id
WHERE b.name = "Samsung" AND w.city = "Kraków" AND i.quantity > 0 AND p.active = true
ORDER BY p.name;

SELECT
  oi.line_no,
  p.product_id,
  p.stock_keeping_unit,
  p.name,
  oi.quantity,
  oi.unit_price_cents,
  (oi.quantity * oi.unit_price_cents) AS line_total_cents
FROM `perf_bucket`.`shop`.`order_items` oi
JOIN `perf_bucket`.`shop`.`products` p ON p.product_id = oi.product_id
WHERE oi.order_id = 1
ORDER BY oi.line_no;

SELECT
  p.product_id,
  p.stock_keeping_unit,
  p.name,
  p.active,
  COALESCE(SUM(i.quantity), 0) AS total_stock
FROM `perf_bucket`.`shop`.`products` p
LEFT JOIN `perf_bucket`.`shop`.`inventory` i ON i.product_id = p.product_id
WHERE p.product_id = 1
GROUP BY p.product_id, p.stock_keeping_unit, p.name, p.active;

SELECT COUNT(DISTINCT c.email) AS total
FROM `perf_bucket`.`shop`.`order_payments` op
JOIN `perf_bucket`.`shop`.`orders` o ON o.order_id = op.order_id
JOIN `perf_bucket`.`shop`.`customers` c ON c.customer_id = o.customer_id
JOIN `perf_bucket`.`shop`.`payment_methods` pm ON pm.payment_method_id = op.payment_method_id
WHERE pm.code = "BLIK";

SELECT
  o.order_id,
  o.created_at,
  o.status,
  o.total_cents,
  o.currency,
  op.order_payment_id,
  pm.code AS payment_method_code,
  pm.name AS payment_method_name,
  op.provider,
  op.status AS payment_status,
  op.amount_cents AS payment_amount,
  op.paid_at,
  oi.line_no,
  oi.quantity,
  oi.unit_price_cents,
  pr.stock_keeping_unit,
  pr.name AS product_name,
  b.name AS brand_name,
  c.name AS category_name
FROM `perf_bucket`.`shop`.`orders` o
JOIN `perf_bucket`.`shop`.`order_items` oi ON oi.order_id = o.order_id
JOIN `perf_bucket`.`shop`.`products` pr ON pr.product_id = oi.product_id
LEFT JOIN `perf_bucket`.`shop`.`brands` b ON b.brand_id = pr.brand_id
LEFT JOIN `perf_bucket`.`shop`.`categories` c ON c.category_id = pr.category_id
LEFT JOIN `perf_bucket`.`shop`.`order_payments` op ON op.order_id = o.order_id
LEFT JOIN `perf_bucket`.`shop`.`payment_methods` pm ON pm.payment_method_id = op.payment_method_id
WHERE o.customer_id = 1
ORDER BY o.created_at DESC, oi.line_no, op.created_at;
