"""Small web page over the graph. Run: python web/server.py, then open http://localhost:8000"""
import sys
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse

WEB = Path(__file__).resolve().parent
sys.path.insert(0, str(WEB.parent / "app"))
from db import connect  # noqa: E402

NET = "NOT o.status IN ['Cancelled', 'Returned']"
ORDERS_SHOWN = 8


@asynccontextmanager
async def lifespan(app):
    app.state.driver = connect()
    yield
    app.state.driver.close()


app = FastAPI(title="Order graph demo", lifespan=lifespan)


def run(cypher, **params):
    """Run a parameterised query and return plain dictionaries."""
    records, _, _ = app.state.driver.execute_query(cypher, **params)
    return [record.data() for record in records]


@app.get("/")
def page():
    return FileResponse(WEB / "index.html")


@app.get("/api/overview")
def overview():
    totals = run(f"""
        CALL () {{ MATCH (o:Order) RETURN count(o) AS orders,
                  round(sum(CASE WHEN {NET} THEN o.total_amount ELSE 0 END)) AS revenue }}
        CALL () {{ MATCH (c:Customer) RETURN count(c) AS customers }}
        CALL () {{ MATCH (p:Product) RETURN count(p) AS products }}
        RETURN orders, revenue, customers, products""")[0]
    categories = run(f"""
        MATCH (o:Order)-[:CONTAINS]->()-[:IN_CATEGORY]->(c:Category) WHERE {NET}
        RETURN c.name AS name, round(sum(o.total_amount)) AS value ORDER BY value DESC""")
    cities = run(f"""
        MATCH (o:Order)-[:SHIPPED_TO]->(c:City) WHERE {NET}
        RETURN c.name AS name, round(sum(o.total_amount)) AS value ORDER BY value DESC""")
    return {"totals": totals, "categories": categories, "cities": cities}


@app.get("/api/choices")
def choices():
    return {
        "customers": [r["id"] for r in run(f"""
            MATCH (c:Customer)-[:PLACED]->(o:Order) WHERE {NET}
            RETURN c.customer_id AS id, sum(o.total_amount) AS spent
            ORDER BY spent DESC LIMIT 25""")],
        "products": [r["name"] for r in run("MATCH (p:Product) RETURN p.name AS name ORDER BY name")],
    }


@app.get("/api/customer/{customer_id}")
def customer(customer_id: str):
    rows = run("""
        MATCH (:Customer {customer_id: $id})-[:PLACED]->(o:Order)
              -[line:CONTAINS]->(p:Product)-[:IN_CATEGORY]->(c:Category)
        RETURN o.order_id AS order_id, toString(date(o.ordered_at)) AS date, o.status AS status,
               o.total_amount AS amount, line.quantity AS quantity,
               p.name AS product, c.name AS category
        ORDER BY date DESC""", id=customer_id)
    if not rows:
        raise HTTPException(404, "No customer with that ID")
    recommendations = run("""
        MATCH (me:Customer {customer_id: $id})-[:PLACED]->()-[:CONTAINS]->(p:Product)
        WITH me, collect(DISTINCT p) AS mine
        MATCH (other:Customer)-[:PLACED]->()-[:CONTAINS]->(p:Product)
        WHERE other <> me AND p IN mine
        WITH mine, other, count(DISTINCT p) AS overlap
        WHERE overlap >= CASE WHEN size(mine) < 2 THEN 1 ELSE 2 END
        MATCH (other)-[:PLACED]->()-[:CONTAINS]->(rec:Product)
        WHERE NOT rec IN mine
        WITH DISTINCT rec, other, overlap
        RETURN rec.name AS product, count(other) AS customers, sum(overlap) AS score
        ORDER BY score DESC, product LIMIT 5""", id=customer_id)
    return {"orders": rows[:ORDERS_SHOWN], "total_orders": len(rows),
            "recommendations": recommendations}


@app.get("/api/also-bought")
def also_bought(product: str = Query(max_length=80)):
    return run("""
        MATCH (:Product {name: $name})<-[:CONTAINS]-()<-[:PLACED]-(c:Customer)
        MATCH (c)-[:PLACED]->()-[:CONTAINS]->(other:Product)
        WHERE other.name <> $name
        RETURN other.name AS name, count(DISTINCT c) AS value
        ORDER BY value DESC, name LIMIT 5""", name=product)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
