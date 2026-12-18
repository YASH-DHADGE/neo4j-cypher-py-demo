# E-commerce orders as a graph: Neo4j, Cypher and Python

5,000 **synthetic** e-commerce orders loaded into Neo4j as a graph, queried with
Cypher from Python, and shown on a small web page.

![Web page](docs/screenshots/web-page.png)

## 1. Graph model

```
(Customer)-[:PLACED]->(Order)-[:CONTAINS]->(Product)-[:IN_CATEGORY]->(Category)
(Order)-[:SHIPPED_TO]->(City)-[:IN_STATE]->(State)
(Order)-[:PAID_WITH]->(PaymentMethod)
```

| Node | Count | Key property | Other properties |
|---|---|---|---|
| Customer | 1,440 | `customer_id` | |
| Order | 5,000 | `order_id` | `ordered_at`, `total_amount`, `status`, `delivery_days`, `rating` |
| Product | 23 | `name` | `price` |
| Category | 5 | `name` | |
| City | 10 | `name` | `location` |
| State | 9 | `name` | |
| PaymentMethod | 5 | `name` | |

That is 6,492 nodes and 20,033 relationships.

- **Node:** a thing, such as one customer or one product.
- **Relationship:** a named, directed link between two nodes. `CONTAINS` also
  holds `quantity`, `unit_price` and `discount_pct`.
- **Property:** a value stored on a node or relationship.
- The city is linked to the order, not the customer, because in this data one
  customer has orders in different cities.

## 2. Run it

You need Docker Desktop (running), Python 3.10 or newer and about 2 GB of free RAM.

```powershell
Copy-Item .env.example .env      # only if .env does not exist; then set a password
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
docker compose up -d
.venv\Scripts\python app\load_data.py      # build the graph
.venv\Scripts\python app\run_queries.py    # 18 queries, saved to queries\results.txt
.venv\Scripts\python app\crud_demo.py      # create, read, update, delete
.venv\Scripts\python app\profile_demo.py   # query tuning with PROFILE
.venv\Scripts\python web\server.py         # web page on http://localhost:8000
```

On macOS or Linux, use `cp` and `.venv/bin/python`.

Neo4j Browser is at <http://localhost:7474>. The user name is `neo4j` and the
password is in your `.env` file. To see part of the graph as a picture:

```cypher
MATCH path = (:Customer {customer_id: 'CUST0183'})-[:PLACED]->()-[*1..2]->()
RETURN path;
```

Stop with `docker compose down`. Add `-v` to also delete the graph.

## 3. Queries

| Query | Shows |
|---|---|
| Q1, Q2 | Counting nodes and relationships |
| Q3 | Filtering with `WHERE` |
| Q4 | Walking from a customer to the products bought |
| Q5, Q7, Q8 | Aggregation: `count`, `sum` |
| Q6 | Multi-hop path: order, city, state |
| Q9 | `WITH` and `collect` for the best item per group |
| Q10 | `OPTIONAL MATCH`, keeping rows with no match |
| Q11 | "Customers also bought" |
| Q12 | Delivery time against rating |
| Q13 | Similar customers (Jaccard similarity) |
| Q14 | Scored recommendations |
| Q15 | `shortestPath` between two customers |
| Q16 | Products bought by the same customers |
| Q17 | `CALL` subquery: top 2 products per category |
| Q18 | Date functions: orders per month |

Q1 to Q12 are in `queries/queries.cypher`, Q13 to Q18 in `queries/advanced.cypher`.

## 4. Query tuning

`app/profile_demo.py` runs one query with `PROFILE` before and after adding an
index on `Order.total_amount`:

| | Plan | Database hits |
|---|---|---|
| Without an index | Scan every order, then filter | 10,001 |
| With an index | Index range seek | 10 |

The loader also creates a unique constraint on each key, so `MERGE` finds
existing nodes quickly and cannot create duplicates.

## 5. Web page

`web/server.py` is a FastAPI application and `web/index.html` is the page. It
shows totals, revenue by category and city, one customer drawn as a graph,
recommendations, and "also bought". Every value sent from the page goes into
Cypher as a parameter, never by building query text. It listens on your own
computer only.

## 6. Why a graph?

Q11, Q14 and Q15 follow chains of links. In Cypher the query reads like the path
itself. In a relational database each step is another join, and a shortest path
needs a recursive query.

## 7. Files

| Path | Purpose |
|---|---|
| `docker-compose.yml` | Runs Neo4j |
| `data/orders.csv` | The dataset |
| `app/` | Connection, loader, query runner, CRUD and tuning demos |
| `queries/` | Cypher files and their answers |
| `web/` | Web page |
| `docs/` | Screenshot and video script |

## 8. Limits

- The data is made up and purchases are random, so recommendations show the
  technique, not real buying patterns.
- This is a local demo. A real deployment would need user accounts, encrypted
  connections and backups.
