"""Wycina mniejsze zestawy z database/seed/1_000_000.

Zostawia slowniki w calosci. Klienci o id <= limit, ich zamowienia,
platnosci i pozycje, oraz produkty i stany, ktore w tych pozycjach wystepuja.
"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "seed"
SOURCE = ROOT / "1_000_000"
LIMITS = (100_000, 500_000)

DICT_FILES = (
    "0_brands.csv",
    "0_categories.csv",
    "0_payment_methods.csv",
    "0_warehouses.csv",
)


def open_out(folder: Path, name: str):
    folder.mkdir(parents=True, exist_ok=True)
    return (folder / name).open("w", newline="", encoding="utf-8")


def copy_dicts():
    for limit in LIMITS:
        dest = ROOT / f"{limit:_}"
        dest.mkdir(parents=True, exist_ok=True)
        for name in DICT_FILES:
            target = dest / name
            target.write_bytes((SOURCE / name).read_bytes())


def stream(name: str):
    with (SOURCE / name).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        header = next(reader)
        yield header
        for row in reader:
            if row and any(cell.strip() for cell in row):
                yield row


def main():
    copy_dicts()
    folders = {limit: ROOT / f"{limit:_}" for limit in LIMITS}
    order_ids = {limit: set() for limit in LIMITS}
    product_ids = {limit: set() for limit in LIMITS}
    counts = {limit: {} for limit in LIMITS}

    writers = {}
    for limit, folder in folders.items():
        handle = open_out(folder, "1_customers_FIRST_TO_RUN.csv")
        writers[limit] = (handle, csv.writer(handle))
    rows = stream("1_customers_FIRST_TO_RUN.csv")
    header = next(rows)
    for _, writer in writers.values():
        writer.writerow(header)
    for row in rows:
        customer_id = int(row[0])
        for limit, (_, writer) in writers.items():
            if customer_id <= limit:
                writer.writerow(row)
                counts[limit]["customers"] = counts[limit].get("customers", 0) + 1
    for handle, _ in writers.values():
        handle.close()

    writers = {}
    for limit, folder in folders.items():
        handle = open_out(folder, "4_orders_FOURTH_TO_RUN.csv")
        writers[limit] = (handle, csv.writer(handle))
    rows = stream("4_orders_FOURTH_TO_RUN.csv")
    header = next(rows)
    for _, writer in writers.values():
        writer.writerow(header)
    for row in rows:
        customer_id = int(row[1])
        for limit, (_, writer) in writers.items():
            if customer_id <= limit:
                writer.writerow(row)
                order_ids[limit].add(int(row[0]))
                counts[limit]["orders"] = counts[limit].get("orders", 0) + 1
    for handle, _ in writers.values():
        handle.close()

    writers = {}
    for limit, folder in folders.items():
        handle = open_out(folder, "5_order_payments_5TH_TO_RUN.csv")
        writers[limit] = (handle, csv.writer(handle))
    rows = stream("5_order_payments_5TH_TO_RUN.csv")
    header = next(rows)
    for _, writer in writers.values():
        writer.writerow(header)
    for row in rows:
        order_id = int(row[1])
        for limit, (_, writer) in writers.items():
            if order_id in order_ids[limit]:
                writer.writerow(row)
                counts[limit]["order_payments"] = counts[limit].get("order_payments", 0) + 1
    for handle, _ in writers.values():
        handle.close()

    writers = {}
    for limit, folder in folders.items():
        handle = open_out(folder, "6_order_items_6TH_TO_RUN.csv")
        writers[limit] = (handle, csv.writer(handle))
    rows = stream("6_order_items_6TH_TO_RUN.csv")
    header = next(rows)
    for _, writer in writers.values():
        writer.writerow(header)
    for row in rows:
        order_id = int(row[0])
        for limit, (_, writer) in writers.items():
            if order_id in order_ids[limit]:
                writer.writerow(row)
                product_ids[limit].add(int(row[2]))
                counts[limit]["order_items"] = counts[limit].get("order_items", 0) + 1
    for handle, _ in writers.values():
        handle.close()

    writers = {}
    for limit, folder in folders.items():
        handle = open_out(folder, "2_products_SECOND_TO_RUN.csv")
        writers[limit] = (handle, csv.writer(handle))
    rows = stream("2_products_SECOND_TO_RUN.csv")
    header = next(rows)
    for _, writer in writers.values():
        writer.writerow(header)
    for row in rows:
        product_id = int(row[0])
        for limit, (_, writer) in writers.items():
            if product_id in product_ids[limit]:
                writer.writerow(row)
                counts[limit]["products"] = counts[limit].get("products", 0) + 1
    for handle, _ in writers.values():
        handle.close()

    writers = {}
    for limit, folder in folders.items():
        handle = open_out(folder, "3_inventory_THIRD_TO_RUN.csv")
        writers[limit] = (handle, csv.writer(handle))
    rows = stream("3_inventory_THIRD_TO_RUN.csv")
    header = next(rows)
    for _, writer in writers.values():
        writer.writerow(header)
    for row in rows:
        product_id = int(row[1])
        for limit, (_, writer) in writers.items():
            if product_id in product_ids[limit]:
                writer.writerow(row)
                counts[limit]["inventory"] = counts[limit].get("inventory", 0) + 1
    for handle, _ in writers.values():
        handle.close()

    for limit, table_counts in counts.items():
        print(limit, table_counts)


if __name__ == "__main__":
    main()
