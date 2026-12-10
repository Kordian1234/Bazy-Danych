const fs = require("fs");
const outPath = process.env.OUT || "/tmp/mongo_explain.txt";
fs.writeFileSync(outPath, "");

function log(line) {
  fs.appendFileSync(outPath, line + "\n");
  print(line);
}

function collect(node, acc, depth) {
  if (!node || typeof node !== "object" || depth > 6) {
    return;
  }
  if (!Array.isArray(node) && node.executionTimeMillis != null && node.executionStages) {
    acc.push("executionTimeMillis=" + node.executionTimeMillis + " nReturned=" + node.nReturned + " docsExamined=" + node.totalDocsExamined + " keysExamined=" + node.totalKeysExamined);
  }
  if (!Array.isArray(node) && node.stage && (node.executionTimeMillisEstimate != null || node.indexName)) {
    acc.push("stage=" + node.stage + (node.indexName ? " index=" + node.indexName : "") + (node.executionTimeMillisEstimate != null ? " estimateMs=" + node.executionTimeMillisEstimate : "") + " nReturned=" + node.nReturned);
  }
  const values = Array.isArray(node) ? node : Object.entries(node).filter(([key]) => key !== "serverInfo" && key !== "serverParameters" && key !== "command").map(([, value]) => value);
  for (const value of values) {
    if (value && typeof value === "object") {
      collect(value, acc, depth + 1);
    }
  }
}

function run(name, collection, pipeline) {
  const started = Date.now();
  log("START " + name);
  try {
    const explained = db.getCollection(collection).explain("executionStats").aggregate(pipeline, { maxTimeMS: 180000 });
    const acc = [];
    collect(explained, acc, 0);
    const unique = [...new Set(acc)].slice(0, 40);
    log("DONE " + name + " wallMs=" + (Date.now() - started));
    for (const line of unique) {
      log("  " + line);
    }
  } catch (error) {
    log("FAIL " + name + " wallMs=" + (Date.now() - started) + " " + (error.message || error));
  }
}

run("R1 missing products order 1", "order_items", [
  { $match: { order_id: 1 } },
  { $lookup: { from: "products", localField: "product_id", foreignField: "product_id", as: "product" } },
  { $unwind: "$product" },
  { $lookup: { from: "inventory", localField: "product_id", foreignField: "product_id", as: "inv" } },
  { $addFields: { total_stock: { $sum: "$inv.quantity" } } },
  { $match: { $expr: { $lt: ["$total_stock", "$quantity"] } } },
  { $project: { _id: 0, line_no: 1, product_id: "$product.product_id", stock_keeping_unit: "$product.stock_keeping_unit", name: "$product.name", ordered_quantity: "$quantity", total_stock: 1 } },
  { $sort: { line_no: 1 } }
]);

run("R3 cart order 1", "order_items", [
  { $match: { order_id: 1 } },
  { $lookup: { from: "products", localField: "product_id", foreignField: "product_id", as: "product" } },
  { $unwind: "$product" },
  { $project: { _id: 0, line_no: 1, product_id: "$product.product_id", stock_keeping_unit: "$product.stock_keeping_unit", name: "$product.name", quantity: 1, unit_price_cents: 1, line_total_cents: { $multiply: ["$quantity", "$unit_price_cents"] } } },
  { $sort: { line_no: 1 } }
]);

run("R4 availability product 1", "products", [
  { $match: { product_id: 1 } },
  { $lookup: { from: "inventory", localField: "product_id", foreignField: "product_id", as: "inv" } },
  { $addFields: { total_stock: { $sum: "$inv.quantity" } } },
  { $project: { _id: 0, product_id: 1, stock_keeping_unit: 1, name: 1, active: 1, total_stock: 1 } }
]);

run("R6 customer 1 order details", "orders", [
  { $match: { customer_id: 1 } },
  { $lookup: { from: "order_items", localField: "order_id", foreignField: "order_id", as: "oi" } },
  { $unwind: "$oi" },
  { $lookup: { from: "products", localField: "oi.product_id", foreignField: "product_id", as: "pr" } },
  { $unwind: "$pr" },
  { $lookup: { from: "brands", localField: "pr.brand_id", foreignField: "brand_id", as: "b" } },
  { $unwind: { path: "$b", preserveNullAndEmptyArrays: true } },
  { $lookup: { from: "categories", localField: "pr.category_id", foreignField: "category_id", as: "c" } },
  { $unwind: { path: "$c", preserveNullAndEmptyArrays: true } },
  { $lookup: { from: "order_payments", localField: "order_id", foreignField: "order_id", as: "op" } },
  { $unwind: { path: "$op", preserveNullAndEmptyArrays: true } },
  { $lookup: { from: "payment_methods", localField: "op.payment_method_id", foreignField: "payment_method_id", as: "pm" } },
  { $unwind: { path: "$pm", preserveNullAndEmptyArrays: true } },
  { $sort: { created_at: -1, line_no: 1 } }
]);

run("R2 Samsung Krakow", "products", [
  { $match: { active: true } },
  { $lookup: { from: "brands", localField: "brand_id", foreignField: "brand_id", as: "brand" } },
  { $unwind: "$brand" },
  { $match: { "brand.name": "Samsung" } },
  { $lookup: { from: "inventory", localField: "product_id", foreignField: "product_id", as: "inv" } },
  { $unwind: "$inv" },
  { $match: { "inv.quantity": { $gt: 0 } } },
  { $lookup: { from: "warehouses", localField: "inv.warehouse_id", foreignField: "warehouse_id", as: "warehouse" } },
  { $unwind: "$warehouse" },
  { $match: { "warehouse.city": "Kraków" } },
  { $group: { _id: "$product_id", product_id: { $first: "$product_id" }, stock_keeping_unit: { $first: "$stock_keeping_unit" }, name: { $first: "$name" }, base_price_cents: { $first: "$base_price_cents" }, currency: { $first: "$currency" }, active: { $first: "$active" } } },
  { $project: { _id: 0, product_id: 1, stock_keeping_unit: 1, name: 1, base_price_cents: 1, currency: 1, active: 1 } },
  { $sort: { name: 1 } }
]);

run("R5 BLIK distinct emails", "order_payments", [
  { $lookup: { from: "payment_methods", localField: "payment_method_id", foreignField: "payment_method_id", as: "pm" } },
  { $unwind: "$pm" },
  { $match: { "pm.code": "BLIK" } },
  { $lookup: { from: "orders", localField: "order_id", foreignField: "order_id", as: "order" } },
  { $unwind: "$order" },
  { $lookup: { from: "customers", localField: "order.customer_id", foreignField: "customer_id", as: "customer" } },
  { $unwind: "$customer" },
  { $group: { _id: "$customer.email" } },
  { $count: "totalCount" }
]);

log("FINISHED");
