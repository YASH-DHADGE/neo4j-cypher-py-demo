// Advanced queries: recommendations, paths, subqueries and dates.
// Run with: python app/run_queries.py

// Q13. Similar customers (Jaccard): shared products divided by all products of both
MATCH (me:Customer {customer_id: 'CUST0169'})-[:PLACED]->()-[:CONTAINS]->(p:Product)
WITH me, collect(DISTINCT p) AS mine
MATCH (other:Customer)-[:PLACED]->()-[:CONTAINS]->(p:Product)
WHERE other <> me
WITH mine, other, collect(DISTINCT p) AS theirs
WITH other, size([x IN theirs WHERE x IN mine]) AS shared, size(mine) AS my_count,
     size(theirs) AS their_count
WHERE shared > 0
RETURN other.customer_id AS customer, shared,
       round(1.0 * shared / (my_count + their_count - shared), 2) AS similarity
ORDER BY similarity DESC, shared DESC, customer
LIMIT 5;

// Q14. Scored recommendation: products that similar customers bought and this one has not
MATCH (me:Customer {customer_id: 'CUST0169'})-[:PLACED]->()-[:CONTAINS]->(p:Product)
WITH me, collect(DISTINCT p) AS mine
MATCH (other:Customer)-[:PLACED]->()-[:CONTAINS]->(p:Product)
WHERE other <> me AND p IN mine
WITH mine, other, count(DISTINCT p) AS overlap
WHERE overlap >= 2
MATCH (other)-[:PLACED]->()-[:CONTAINS]->(rec:Product)
WHERE NOT rec IN mine
WITH DISTINCT rec, other, overlap
RETURN rec.name AS product, count(other) AS similar_customers, sum(overlap) AS score
ORDER BY score DESC, product
LIMIT 5;

// Q15. Shortest path: how are two customers connected?
MATCH (a:Customer {customer_id: 'CUST0183'}), (b:Customer {customer_id: 'CUST0169'})
MATCH path = shortestPath((a)-[:PLACED|CONTAINS*..8]-(b))
RETURN [n IN nodes(path) | coalesce(n.customer_id, n.order_id, n.name)] AS path,
       length(path) AS hops;

// Q16. Product affinity: pairs most often bought by the same customer
MATCH (a:Product)<-[:CONTAINS]-()<-[:PLACED]-(c:Customer)-[:PLACED]->()-[:CONTAINS]->(b:Product)
WHERE a.name < b.name
RETURN a.name AS first_product, b.name AS second_product, count(DISTINCT c) AS customers
ORDER BY customers DESC, first_product, second_product
LIMIT 5;

// Q17. Subquery (CALL): the top 2 products in every category by net revenue
MATCH (c:Category)
CALL (c) {
  MATCH (c)<-[:IN_CATEGORY]-(p:Product)<-[:CONTAINS]-(o:Order)
  WHERE NOT o.status IN ['Cancelled', 'Returned']
  RETURN p.name AS product, round(sum(o.total_amount)) AS revenue
  ORDER BY revenue DESC
  LIMIT 2
}
RETURN c.name AS category, product, revenue
ORDER BY category, revenue DESC;

// Q18. Dates: orders and order value for each month
MATCH (o:Order)
RETURN o.ordered_at.month AS month, count(o) AS orders, round(sum(o.total_amount)) AS order_value
ORDER BY month;
