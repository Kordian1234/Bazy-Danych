const fs = require("fs");
const outPath = "/tmp/mongo_indexes.txt";
fs.writeFileSync(outPath, "");

function log(line) {
  fs.appendFileSync(outPath, line + "\n");
  print(line);
}

function idx(collection, keys, options) {
  const started = Date.now();
  log("START " + options.name);
  db.getCollection(collection).createIndex(keys, options);
  log("DONE " + options.name + " ms=" + (Date.now() - started));
}

idx("customers", { customer_id: 1 }, { name: "idx_customers_customer_id", unique: true });
idx("customers", { email: 1 }, { name: "idx_customers_email", unique: true });
idx("brands", { brand_id: 1 }, { name: "idx_brands_brand_id", unique: true });
idx("brands", { name: 1 }, { name: "idx_brands_name" });
idx("categories", { category_id: 1 }, { name: "idx_categories_category_id", unique: true });
idx("warehouses", { warehouse_id: 1 }, { name: "idx_warehouses_warehouse_id", unique: true });
idx("warehouses", { city: 1 }, { name: "idx_warehouses_city" });
idx("products", { product_id: 1 }, { name: "idx_products_product_id", unique: true });
idx("products", { brand_id: 1, active: 1 }, { name: "idx_products_brand_active" });
idx("products", { category_id: 1 }, { name: "idx_products_category" });
idx("inventory", { warehouse_id: 1, product_id: 1 }, { name: "idx_inventory_warehouse_product", unique: true });
idx("inventory", { product_id: 1, quantity: 1 }, { name: "idx_inventory_product_quantity" });
idx("orders", { order_id: 1 }, { name: "idx_orders_order_id", unique: true });
idx("orders", { customer_id: 1, created_at: -1 }, { name: "idx_orders_customer_created" });
idx("order_items", { order_id: 1, line_no: 1 }, { name: "idx_order_items_order_line" });
idx("order_items", { product_id: 1 }, { name: "idx_order_items_product" });
idx("order_payments", { order_payment_id: 1 }, { name: "idx_order_payments_order_payment_id", unique: true });
idx("order_payments", { order_id: 1, created_at: 1 }, { name: "idx_order_payments_order_created" });
idx("order_payments", { payment_method_id: 1, order_id: 1 }, { name: "idx_order_payments_method_order" });
idx("payment_methods", { payment_method_id: 1 }, { name: "idx_payment_methods_payment_method_id", unique: true });
idx("payment_methods", { code: 1 }, { name: "idx_payment_methods_code", unique: true });
log("FINISHED");
