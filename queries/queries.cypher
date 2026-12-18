// Run these one at a time in Neo4j Browser (http://localhost:7474),
// or all together with: python app/run_queries.py
// "Net revenue" leaves out cancelled and returned orders.

// Q1. How many nodes of each kind are there?
MATCH (n)
RETURN labels(n)[0] AS label, count(*) AS nodes
ORDER BY nodes DESC;

// Q2. How many relationships of each kind are there?
MATCH ()-[r]->()
RETURN type(r) AS relationship, count(*) AS total
ORDER BY total DESC;

// Q3. Filtering: the biggest delivered orders
MATCH (o:Order)
WHERE o.status = 'Delivered' AND o.total_amount >= 20000
RETURN o.order_id AS order_id, o.total_amount AS amount, o.rating AS rating
ORDER BY amount DESC
LIMIT 10;

// Q4. Traversal: everything one customer bought
MATCH (:Customer {customer_id: 'CUST0183'})-[:PLACED]->(o:Order)-[line:CONTAINS]->(p:Product)
RETURN o.order_id AS order_id, toString(date(o.ordered_at)) AS date,
       p.name AS product, line.quantity AS quantity, o.total_amount AS amount
ORDER BY date;

// Q5. Aggregation: net revenue by category
MATCH (o:Order)-[:CONTAINS]->(:Product)-[:IN_CATEGORY]->(c:Category)
WHERE NOT o.status IN ['Cancelled', 'Returned']
RETURN c.name AS category, count(o) AS orders, round(sum(o.total_amount)) AS net_revenue
ORDER BY net_revenue DESC;

// Q6. Multi-hop: orders and net revenue for each city and its state
MATCH (o:Order)-[:SHIPPED_TO]->(city:City)-[:IN_STATE]->(state:State)
RETURN state.name AS state, city.name AS city, count(o) AS orders,
       round(sum(CASE WHEN o.status IN ['Cancelled', 'Returned'] THEN 0 ELSE o.total_amount END))
         AS net_revenue
ORDER BY net_revenue DESC;

// Q7. Top 5 customers by money spent
MATCH (c:Customer)-[:PLACED]->(o:Order)
WHERE NOT o.status IN ['Cancelled', 'Returned']
RETURN c.customer_id AS customer, count(o) AS orders, round(sum(o.total_amount)) AS spent
ORDER BY spent DESC
LIMIT 5;

// Q8. Which payment methods are used?
MATCH (o:Order)-[:PAID_WITH]->(m:PaymentMethod)
RETURN m.name AS method, count(o) AS orders
ORDER BY orders DESC;

// Q9. WITH and collect: the best-selling product in each city
MATCH (city:City)<-[:SHIPPED_TO]-(:Order)-[line:CONTAINS]->(p:Product)
WITH city, p, sum(line.quantity) AS units
ORDER BY units DESC, p.name
WITH city, collect({product: p.name, units: units})[0] AS best
RETURN city.name AS city, best.product AS product, best.units AS units
ORDER BY units DESC;

// Q10. OPTIONAL MATCH: returns for every product, including products with none
MATCH (p:Product)
OPTIONAL MATCH (p)<-[:CONTAINS]-(o:Order {status: 'Returned'})
RETURN p.name AS product, count(o) AS returns
ORDER BY returns DESC, product;

// Q11. Recommendation: customers who bought Running Shoes also bought...
MATCH (:Product {name: 'Running Shoes'})<-[:CONTAINS]-(:Order)<-[:PLACED]-(c:Customer)
MATCH (c)-[:PLACED]->(:Order)-[:CONTAINS]->(other:Product)
WHERE other.name <> 'Running Shoes'
RETURN other.name AS product, count(DISTINCT c) AS customers
ORDER BY customers DESC, product
LIMIT 5;

// Q12. Do slow deliveries get lower ratings?
MATCH (o:Order)
WHERE o.rating IS NOT NULL
RETURN o.delivery_days AS delivery_days, round(avg(o.rating), 2) AS avg_rating,
       count(*) AS orders
ORDER BY delivery_days;
