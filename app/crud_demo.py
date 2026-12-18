"""Create, read, update and delete with parameterised Cypher.

Everything created here carries the extra label :Demo and is removed at the end,
so the loaded data does not change.
"""
from db import connect

CUSTOMER = "DEMO-CUSTOMER"
ORDER = "DEMO-ORDER"


def show(driver, heading):
    records, _, _ = driver.execute_query(
        """
        MATCH (c:Customer:Demo {customer_id: $customer})-[:PLACED]->(o:Order)-[:CONTAINS]->(p:Product)
        RETURN c.customer_id AS customer, o.order_id AS order_id, o.status AS status,
               o.rating AS rating, p.name AS product
        """,
        customer=CUSTOMER)
    print(f"{heading}: {[record.data() for record in records] or 'nothing found'}")


def delete_demo(driver):
    _, summary, _ = driver.execute_query("MATCH (n:Demo) DETACH DELETE n")
    return summary.counters.nodes_deleted


def main():
    with connect() as driver:
        delete_demo(driver)  # in case an earlier run was interrupted
        try:
            # CREATE: a new customer and order, linked to a product that already exists
            _, summary, _ = driver.execute_query(
                """
                MATCH (p:Product {name: $product})
                CREATE (c:Customer:Demo {customer_id: $customer})
                CREATE (o:Order:Demo {order_id: $order, status: 'Shipped', total_amount: p.price})
                CREATE (c)-[:PLACED]->(o)-[:CONTAINS {quantity: 1, unit_price: p.price}]->(p)
                """,
                product="Running Shoes", customer=CUSTOMER, order=ORDER)
            if not summary.counters.nodes_created:
                raise SystemExit("Load the data first: python app/load_data.py")
            print(f"Created {summary.counters.nodes_created} nodes and "
                  f"{summary.counters.relationships_created} relationships")

            show(driver, "Read")

            # UPDATE
            driver.execute_query(
                "MATCH (o:Order:Demo {order_id: $order}) SET o.status = $status, o.rating = $rating",
                order=ORDER, status="Delivered", rating=5)
            show(driver, "After update")
        finally:
            # DELETE
            print(f"Deleted {delete_demo(driver)} demo nodes")
        show(driver, "After delete")


if __name__ == "__main__":
    main()
