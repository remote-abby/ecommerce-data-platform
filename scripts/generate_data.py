#!/usr/bin/env python3
"""Generate deterministic synthetic e-commerce snapshots and CDC events."""

import argparse
import csv
import json
import random
from datetime import date, datetime, timedelta, timezone
from pathlib import Path


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="datasets/generated")
    parser.add_argument("--customers", type=int, default=100)
    parser.add_argument("--orders", type=int, default=500)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.customers < 1 or args.orders < 1:
        parser.error("customers and orders must be positive")

    rng = random.Random(args.seed)
    root = Path(args.output_dir)
    batch_id = f"synthetic-{args.seed:04d}"
    countries = ["India", "United States", "United Kingdom", "Singapore"]
    categories = ["Electronics", "Home", "Books", "Sports", "Fashion"]
    methods = ["card", "upi", "netbanking", "wallet"]
    statuses = ["created", "shipped", "delivered", "cancelled"]
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)

    customers = [{
        "customer_id": f"C{i:06d}", "first_name": f"First{i}",
        "last_name": f"Last{i}", "email": f"customer{i}@example.test",
        "country": rng.choice(countries),
        "signup_date": (date(2023, 1, 1) + timedelta(days=rng.randrange(1000))).isoformat(),
    } for i in range(1, args.customers + 1)]
    products = [{
        "product_id": f"P{i:05d}", "product_name": f"Product {i}",
        "category": rng.choice(categories), "price": f"{rng.uniform(5, 500):.2f}",
    } for i in range(1, max(21, args.customers // 2) + 1)]

    orders, items, payments = [], [], []
    item_id = payment_id = 1
    for i in range(1, args.orders + 1):
        order_id = f"O{i:07d}"
        customer = rng.choice(customers)
        order_time = now - timedelta(days=rng.randrange(365), minutes=rng.randrange(1440))
        line_count = rng.randint(1, 4)
        order_total = 0.0
        for _ in range(line_count):
            product = rng.choice(products)
            qty = rng.randint(1, 3)
            unit_price = float(product["price"])
            order_total += qty * unit_price
            items.append({"order_item_id": item_id, "order_id": order_id,
                          "product_id": product["product_id"], "quantity": qty,
                          "unit_price": f"{unit_price:.2f}"})
            item_id += 1
        orders.append({"order_id": order_id, "customer_id": customer["customer_id"],
                       "order_date": order_time.isoformat(), "status": rng.choice(statuses),
                       "total_amount": f"{order_total:.2f}"})
        # One or occasionally two payments to exercise payment/order grain separation.
        payment_count = 2 if rng.random() < 0.08 else 1
        remaining = order_total
        for p in range(payment_count):
            amount = remaining if p == payment_count - 1 else round(remaining * 0.4, 2)
            remaining -= amount
            payments.append({"payment_id": payment_id, "order_id": order_id,
                             "payment_date": (order_time + timedelta(minutes=rng.randrange(1, 180))).isoformat(),
                             "payment_method": rng.choice(methods), "amount": f"{amount:.2f}",
                             "payment_status": "success" if rng.random() > 0.05 else "failed"})
            payment_id += 1

    for name, rows in [("customers", customers), ("products", products), ("orders", orders),
                       ("order_items", items), ("payments", payments)]:
        write_csv(root / "source" / f"{name}.csv", rows)

    # Explicit CDC examples: update a customer, then a stale older update,
    # and delete a synthetic product. Sequence numbers define event order.
    cdc = [
        {"entity": "customers", "record_key": customers[0]["customer_id"], "op": "U",
         "source_sequence": 2, "event_timestamp": now.isoformat(), "batch_id": batch_id,
         "payload": {**customers[0], "country": "Singapore"}},
        {"entity": "customers", "record_key": customers[0]["customer_id"], "op": "U",
         "source_sequence": 1, "event_timestamp": (now - timedelta(days=1)).isoformat(), "batch_id": batch_id,
         "payload": customers[0]},
        {"entity": "products", "record_key": products[-1]["product_id"], "op": "D",
         "source_sequence": 3, "event_timestamp": now.isoformat(), "batch_id": batch_id,
         "payload": None},
    ]
    cdc_path = root / "synthetic_cdc" / "events.jsonl"
    cdc_path.parent.mkdir(parents=True, exist_ok=True)
    with cdc_path.open("w", encoding="utf-8") as handle:
        for event in cdc:
            handle.write(json.dumps(event, sort_keys=True) + "\n")

    manifest = {"batch_id": batch_id, "seed": args.seed, "generated_at": now.isoformat(),
                "counts": {"customers": len(customers), "products": len(products),
                           "orders": len(orders), "order_items": len(items), "payments": len(payments),
                           "cdc_events": len(cdc)}}
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
