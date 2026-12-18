"""Query tuning: compare the plan of one query before and after adding an index.

PROFILE runs a query and reports "db hits", the amount of work each step did.
The index is removed at the end, so the demo can be repeated.
"""
from db import connect

QUERY = "MATCH (o:Order) WHERE o.total_amount >= $minimum RETURN count(o) AS orders"
INDEX = "demo_order_amount"


def steps(plan):
    """Walk the plan tree and return (operator, db hits) for every step."""
    found = [(plan["operatorType"].split("@")[0], plan.get("dbHits", 0))]
    for child in plan.get("children", []):
        found += steps(child)
    return found


def profile(driver, heading):
    records, summary, _ = driver.execute_query("PROFILE " + QUERY, minimum=50000)
    plan = steps(summary.profile)
    total = sum(hits for _, hits in plan)
    print(f"\n{heading}: {records[0]['orders']} orders found, {total} db hits")
    for operator, hits in plan:
        print(f"  {operator:24} {hits}")
    return total


def main():
    print(QUERY.replace("$minimum", "50000"))
    with connect() as driver:
        driver.execute_query(f"DROP INDEX {INDEX} IF EXISTS")
        before = profile(driver, "Without an index")
        driver.execute_query(f"CREATE INDEX {INDEX} FOR (o:Order) ON (o.total_amount)")
        try:
            driver.execute_query("CALL db.awaitIndexes()")
            after = profile(driver, "With an index")
        finally:
            driver.execute_query(f"DROP INDEX {INDEX} IF EXISTS")
    print(f"\nThe index cut the work from {before} to {after} db hits.")


if __name__ == "__main__":
    main()
