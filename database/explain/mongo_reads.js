const dbName = db.getSiblingDB("performance_test");

function timeOf(explain) {
  const stats = explain.executionStats || (explain.stages && explain.stages[0] && explain.stages[0].$cursor && explain.stages[0].$cursor.executionStats);
  if (stats && stats.executionTimeMillis != null) {
    return stats.executionTimeMillis;
  }
  return "brak executionTimeMillis";
}

function run(name, collection, pipeline) {
  const explained = dbName.getCollection(collection).explain("executionStats").aggregate(pipeline);
  print("===== " + name + " =====");
  print("executionTimeMillis=" + timeOf(explained));
  printjson(explained);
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

run("R6 order details customer 1", "orders", [
  { $match: { customer_id: 1 } },
  { $lookup: { from: "order_items", localField: "order_id", foreignField: "order_id", as: "oi" } },
  { $unwind: "$oi" },
  { $lookup: { from: "products", localField: "oi.product_id", foreignField: "product_id", as: "pr" } },
  { $unwind: "$pr" },
  { $lookup: { from: "order_payments", localField: "order_id", foreignField: "order_id", as: "op" } },
  { $unwind: { path: "$op", preserveNullAndEmptyArrays: true } }
]);
