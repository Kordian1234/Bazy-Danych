#!/bin/bash
set -u
OUT=/tmp/couchbase_with_indexes.txt
: > "$OUT"
log() { echo "$1" | tee -a "$OUT"; }

q() {
  local name="$1"
  local stmt="$2"
  log "START $name"
  curl -s -u Administrator:password http://localhost:8093/query/service \
    --data-urlencode "statement=EXPLAIN $stmt" \
    --data-urlencode "timeout=600s" > "/tmp/${name}.explain.json"
  curl -s -u Administrator:password http://localhost:8093/query/service \
    --data-urlencode "statement=$stmt" \
    --data-urlencode "timeout=600s" > "/tmp/${name}.exec.json"
  log "DONE $name"
  python3 - "$name" "/tmp/${name}.exec.json" >> "$OUT" <<'PY'
import json, sys
name, path = sys.argv[1], sys.argv[2]
data = json.load(open(path, encoding="utf-8"))
err = ""
if data.get("errors"):
    err = data["errors"][0].get("msg", "")[:240]
metrics = data.get("metrics") or {}
print(f"{name} status={data.get('status')} executionTime={metrics.get('executionTime')} resultCount={metrics.get('resultCount')} {err}")
PY
}

idx() {
  local name="$1"
  local stmt="$2"
  log "START $name"
  curl -s -u Administrator:password http://localhost:8093/query/service \
    --data-urlencode "statement=$stmt" \
    --data-urlencode "timeout=1200s" \
    | python3 -c "import json,sys; d=json.load(sys.stdin); err=(d.get('errors') or [{}])[0].get('msg',''); print(d.get('status'), err[:200])" \
    | tee -a "$OUT"
  log "DONE $name"
}

idx brands_name "CREATE INDEX IF NOT EXISTS idx_brands_name ON \`perf_bucket\`.\`shop_100k\`.\`brands\`(name)"
idx brands_id "CREATE INDEX IF NOT EXISTS idx_brands_brand_id ON \`perf_bucket\`.\`shop_100k\`.\`brands\`(brand_id)"
idx warehouses_city "CREATE INDEX IF NOT EXISTS idx_warehouses_city ON \`perf_bucket\`.\`shop_100k\`.\`warehouses\`(city)"
idx warehouses_id "CREATE INDEX IF NOT EXISTS idx_warehouses_warehouse_id ON \`perf_bucket\`.\`shop_100k\`.\`warehouses\`(warehouse_id)"
idx categories_id "CREATE INDEX IF NOT EXISTS idx_categories_category_id ON \`perf_bucket\`.\`shop_100k\`.\`categories\`(category_id)"
idx payment_code "CREATE INDEX IF NOT EXISTS idx_payment_methods_code ON \`perf_bucket\`.\`shop_100k\`.\`payment_methods\`(code)"
idx payment_id "CREATE INDEX IF NOT EXISTS idx_payment_methods_id ON \`perf_bucket\`.\`shop_100k\`.\`payment_methods\`(payment_method_id)"
idx customers_email "CREATE INDEX IF NOT EXISTS idx_customers_email ON \`perf_bucket\`.\`shop_100k\`.\`customers\`(email)"
idx customers_id "CREATE INDEX IF NOT EXISTS idx_customers_customer_id ON \`perf_bucket\`.\`shop_100k\`.\`customers\`(customer_id)"
idx products_id "CREATE INDEX IF NOT EXISTS idx_products_product_id ON \`perf_bucket\`.\`shop_100k\`.\`products\`(product_id)"
idx products_brand "CREATE INDEX IF NOT EXISTS idx_products_brand_active ON \`perf_bucket\`.\`shop_100k\`.\`products\`(brand_id, active)"
idx products_category "CREATE INDEX IF NOT EXISTS idx_products_category ON \`perf_bucket\`.\`shop_100k\`.\`products\`(category_id)"
idx products_active "CREATE INDEX IF NOT EXISTS idx_products_active ON \`perf_bucket\`.\`shop_100k\`.\`products\`(active)"
idx inventory_product "CREATE INDEX IF NOT EXISTS idx_inventory_product ON \`perf_bucket\`.\`shop_100k\`.\`inventory\`(product_id)"
idx inventory_qty "CREATE INDEX IF NOT EXISTS idx_inventory_product_quantity ON \`perf_bucket\`.\`shop_100k\`.\`inventory\`(product_id, quantity)"
idx orders_customer "CREATE INDEX IF NOT EXISTS idx_orders_customer_created ON \`perf_bucket\`.\`shop_100k\`.\`orders\`(customer_id, created_at DESC)"
idx orders_id "CREATE INDEX IF NOT EXISTS idx_orders_order_id ON \`perf_bucket\`.\`shop_100k\`.\`orders\`(order_id)"
idx items_order "CREATE INDEX IF NOT EXISTS idx_order_items_order_line ON \`perf_bucket\`.\`shop_100k\`.\`order_items\`(order_id, line_no)"
idx items_product "CREATE INDEX IF NOT EXISTS idx_order_items_product ON \`perf_bucket\`.\`shop_100k\`.\`order_items\`(product_id)"
idx payments_order "CREATE INDEX IF NOT EXISTS idx_order_payments_order ON \`perf_bucket\`.\`shop_100k\`.\`order_payments\`(order_id)"
idx payments_created "CREATE INDEX IF NOT EXISTS idx_order_payments_order_created ON \`perf_bucket\`.\`shop_100k\`.\`order_payments\`(order_id, created_at)"
idx payments_method "CREATE INDEX IF NOT EXISTS idx_order_payments_method ON \`perf_bucket\`.\`shop_100k\`.\`order_payments\`(payment_method_id)"

q R1 "SELECT oi.line_no, p.product_id, p.stock_keeping_unit, p.name, oi.quantity AS ordered_quantity, COALESCE(SUM(i.quantity), 0) AS total_stock FROM \`perf_bucket\`.\`shop_100k\`.\`order_items\` oi JOIN \`perf_bucket\`.\`shop_100k\`.\`products\` p ON p.product_id = oi.product_id LEFT JOIN \`perf_bucket\`.\`shop_100k\`.\`inventory\` i ON i.product_id = p.product_id WHERE oi.order_id = 1 GROUP BY oi.line_no, p.product_id, p.stock_keeping_unit, p.name, oi.quantity HAVING COALESCE(SUM(i.quantity), 0) < oi.quantity ORDER BY oi.line_no"
q R3 "SELECT oi.line_no, p.product_id, p.stock_keeping_unit, p.name, oi.quantity, oi.unit_price_cents, (oi.quantity * oi.unit_price_cents) AS line_total_cents FROM \`perf_bucket\`.\`shop_100k\`.\`order_items\` oi JOIN \`perf_bucket\`.\`shop_100k\`.\`products\` p ON p.product_id = oi.product_id WHERE oi.order_id = 1 ORDER BY oi.line_no"
q R4 "SELECT p.product_id, p.stock_keeping_unit, p.name, p.active, COALESCE(SUM(i.quantity), 0) AS total_stock FROM \`perf_bucket\`.\`shop_100k\`.\`products\` p LEFT JOIN \`perf_bucket\`.\`shop_100k\`.\`inventory\` i ON i.product_id = p.product_id WHERE p.product_id = 5 GROUP BY p.product_id, p.stock_keeping_unit, p.name, p.active"
q R6 "SELECT o.order_id, o.created_at, o.status, o.total_cents, o.currency, op.order_payment_id, pm.code AS payment_method_code, pm.name AS payment_method_name, op.provider, op.status AS payment_status, op.amount_cents AS payment_amount, op.paid_at, oi.line_no, oi.quantity, oi.unit_price_cents, pr.stock_keeping_unit, pr.name AS product_name, b.name AS brand_name, c.name AS category_name FROM \`perf_bucket\`.\`shop_100k\`.\`orders\` o JOIN \`perf_bucket\`.\`shop_100k\`.\`order_items\` oi ON oi.order_id = o.order_id JOIN \`perf_bucket\`.\`shop_100k\`.\`products\` pr ON pr.product_id = oi.product_id LEFT JOIN \`perf_bucket\`.\`shop_100k\`.\`brands\` b ON b.brand_id = pr.brand_id LEFT JOIN \`perf_bucket\`.\`shop_100k\`.\`categories\` c ON c.category_id = pr.category_id LEFT JOIN \`perf_bucket\`.\`shop_100k\`.\`order_payments\` op ON op.order_id = o.order_id LEFT JOIN \`perf_bucket\`.\`shop_100k\`.\`payment_methods\` pm ON pm.payment_method_id = op.payment_method_id WHERE o.customer_id = 1 ORDER BY o.created_at DESC, oi.line_no, op.created_at"
q R2 "SELECT DISTINCT p.product_id, p.stock_keeping_unit, p.name, p.base_price_cents, p.currency, p.active FROM \`perf_bucket\`.\`shop_100k\`.\`products\` p JOIN \`perf_bucket\`.\`shop_100k\`.\`brands\` b ON b.brand_id = p.brand_id JOIN \`perf_bucket\`.\`shop_100k\`.\`inventory\` i ON i.product_id = p.product_id JOIN \`perf_bucket\`.\`shop_100k\`.\`warehouses\` w ON w.warehouse_id = i.warehouse_id WHERE b.name = \"Samsung\" AND w.city = \"Kraków\" AND i.quantity > 0 AND p.active = true ORDER BY p.name"
q R5 "SELECT COUNT(DISTINCT c.email) AS total FROM \`perf_bucket\`.\`shop_100k\`.\`order_payments\` op JOIN \`perf_bucket\`.\`shop_100k\`.\`orders\` o ON o.order_id = op.order_id JOIN \`perf_bucket\`.\`shop_100k\`.\`customers\` c ON c.customer_id = o.customer_id JOIN \`perf_bucket\`.\`shop_100k\`.\`payment_methods\` pm ON pm.payment_method_id = op.payment_method_id WHERE pm.code = \"BLIK\""
log "FINISHED"
