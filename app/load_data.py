"""Load data/orders.csv into Neo4j as a graph. Safe to run more than once."""
import csv

from db import ROOT, connect

BATCH_SIZE = 1000

# One unique key per label. The constraint also creates the index MERGE needs.
KEYS = {
    "Customer": "customer_id",
    "Order": "order_id",
    "Product": "name",
    "Category": "name",
    "City": "name",
    "State": "name",
    "PaymentMethod": "name",
}

LOAD = """
UNWIND $rows AS row
MERGE (customer:Customer {customer_id: row.customer_id})
MERGE (o:Order {order_id: row.order_id})
  SET o.ordered_at = datetime(row.order_date),
      o.total_amount = row.total_amount,
      o.status = row.order_status,
      o.delivery_days = row.delivery_days,
      o.rating = row.rating
MERGE (product:Product {name: row.product})
  SET product.price = row.unit_price
MERGE (category:Category {name: row.category})
MERGE (city:City {name: row.city})
  SET city.location = point({latitude: row.lat, longitude: row.lon})
MERGE (state:State {name: row.state})
MERGE (payment:PaymentMethod {name: row.payment_method})

MERGE (customer)-[:PLACED]->(o)
MERGE (o)-[line:CONTAINS]->(product)
  SET line.quantity = row.quantity,
      line.unit_price = row.unit_price,
      line.discount_pct = row.discount_pct
MERGE (product)-[:IN_CATEGORY]->(category)
MERGE (o)-[:SHIPPED_TO]->(city)
MERGE (city)-[:IN_STATE]->(state)
MERGE (o)-[:PAID_WITH]->(payment)
"""


def typed(row):
    """CSV gives text only, so convert numbers. Empty values become null."""
    for field in ("quantity", "unit_price", "discount_pct", "delivery_days", "rating"):
        row[field] = int(row[field]) if row[field] else None
    for field in ("total_amount", "lat", "lon"):
        row[field] = float(row[field])
    return row


def main():
    with (ROOT / "data" / "orders.csv").open(encoding="utf-8", newline="") as handle:
        rows = [typed(row) for row in csv.DictReader(handle)]

    with connect() as driver:
        for label, key in KEYS.items():
            driver.execute_query(
                f"CREATE CONSTRAINT {label.lower()}_{key} IF NOT EXISTS "
                f"FOR (n:{label}) REQUIRE n.{key} IS UNIQUE")

        for start in range(0, len(rows), BATCH_SIZE):
            driver.execute_query(LOAD, rows=rows[start:start + BATCH_SIZE])
            print(f"Loaded {min(start + BATCH_SIZE, len(rows))}/{len(rows)} orders")

        records, _, _ = driver.execute_query(
            "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS total ORDER BY total DESC")
        print("\nNodes in the graph:")
        for record in records:
            print(f"  {record['label']:15} {record['total']}")


if __name__ == "__main__":
    main()
