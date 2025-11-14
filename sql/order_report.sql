WITH order_calc AS (
  SELECT
    o.order_id,
    o.order_date,
    o.status,
    o.customer_id,
    c.first_name || ' ' || c.last_name AS customer_name,
    c.email AS customer_email,
    o.total_amount,
    ROUND(IFNULL(SUM(oi.quantity * oi.unit_price),0), 2) AS computed_total,
    IFNULL(SUM(oi.quantity), 0) AS num_items
  FROM orders o
  LEFT JOIN customers c ON o.customer_id = c.customer_id
  LEFT JOIN order_items oi ON o.order_id = oi.order_id
  GROUP BY o.order_id
),
order_cat_spend AS (
  SELECT
    oi.order_id,
    p.category_id,
    cat.category_name,
    SUM(oi.quantity * oi.unit_price) AS cat_spend
  FROM order_items oi
  JOIN products p ON oi.product_id = p.product_id
  JOIN categories cat ON p.category_id = cat.category_id
  GROUP BY oi.order_id, p.category_id
),
order_top_cat AS (
  SELECT ocs.order_id, ocs.category_name
  FROM order_cat_spend ocs
  WHERE (ocs.order_id, ocs.cat_spend) IN (
    SELECT order_id, MAX(cat_spend) FROM order_cat_spend GROUP BY order_id
  )
)
SELECT
  oc.order_id,
  oc.order_date,
  oc.status,
  oc.customer_id,
  oc.customer_name,
  oc.customer_email,
  oc.total_amount,
  oc.computed_total,
  oc.num_items,
  otc.category_name AS top_category
FROM order_calc oc
LEFT JOIN order_top_cat otc ON oc.order_id = otc.order_id
ORDER BY oc.order_date DESC, oc.order_id;
