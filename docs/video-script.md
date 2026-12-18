# Video script (about 5 minutes)

## Before you press record

1. Start Docker Desktop. If the ELK stack is running, stop it to free memory.
2. In `neo4j-demo`:
   ```powershell
   docker compose up -d
   .venv\Scripts\python web\server.py
   ```
3. Open three things: `README.md`, [Neo4j Browser](http://localhost:7474)
   (user `neo4j`, password from `.env`) and the [web page](http://localhost:8000).
4. Open a second terminal in `neo4j-demo` for the Python scripts.
5. Keep `.env` off the screen.
6. Practise once. Say it in your own words; the lines below are a guide.

## 1. Introduction (30 seconds, README)

"This is my Neo4j demo with Cypher and Python. It has 5,000 synthetic orders,
loaded as a graph of customers, orders, products, categories and cities."

## 2. Model and loading (1 minute, README and app/load_data.py)

"Each thing is a node and each link is a relationship: a customer PLACED an
order, which CONTAINS a product. The loader sends the rows in batches with
UNWIND, and uses MERGE, so running it twice does not create duplicates."

## 3. Queries (1.5 minutes, Neo4j Browser)

Run these from the two `.cypher` files:

| Run | Say |
|---|---|
| The path query in README section 2 | "This is one customer as a graph." |
| Q5 | "Net revenue by category, found by following links from orders." |
| Q11 | "Customers who bought running shoes also bought these." |
| Q15 | "The shortest chain of purchases that connects two customers." |

## 4. Python (1 minute, terminal)

```powershell
.venv\Scripts\python app\crud_demo.py
.venv\Scripts\python app\profile_demo.py
```

"This creates, reads, updates and deletes with parameters. This one shows tuning:
with an index, the work drops from 10,001 database hits to 10."

## 5. Web page (1 minute)

Change the customer, point at an order, then change the product. "Each change
runs a Cypher query through Python."

## 6. Close (15 seconds)

"The data is synthetic, so the recommendations show the method rather than real
behaviour. Thank you."
