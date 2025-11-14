# ecom-demo synthetic dataset

This project provides 5 linked CSV files, a ready-to-run ingestion script, and a sample SQL analytics query for a mini e-commerce data warehouse.

## Project structure

- `data/` – synthetic CSV sources generated via `generate_synthetic_data.py`
- `generate_synthetic_data.py` – reproducible CSV generator
- `ingest_to_sqlite.py` – pandas + sqlite3 loader that builds `ecom.db`
- `sql/order_report.sql` – saved JOIN query (see below)
- `package/ecom-demo-sample.zip` – ready-to-share bundle of data + scripts + README

## 1. Prompt to generate the CSVs with any LLM

Use this verbatim message if you want an LLM to emit all five CSVs directly:

```
Generate synthetic e-commerce data and return five CSV files content in plain text: `customers.csv`, `categories.csv`, `products.csv`, `orders.csv`, `order_items.csv`.

Requirements:

* Produce realistic, consistent rows (IDs must match across tables). Use US-style dates (YYYY-MM-DD). Create 50 customers, 10 categories, 100 products, 200 orders, and corresponding order_items (300 rows).
* Schemas:
  * customers.csv: `customer_id (int), first_name, last_name, email, city, state, signup_date (YYYY-MM-DD)`
  * categories.csv: `category_id (int), category_name`
  * products.csv: `product_id (int), category_id (int), product_name, sku, price (decimal), stock (int)`
  * orders.csv: `order_id (int), customer_id (int), order_date (YYYY-MM-DD), total_amount (decimal), status` (status in {placed, shipped, delivered, cancelled})
  * order_items.csv: `order_item_id (int), order_id (int), product_id (int), quantity (int), unit_price (decimal)`
* Ensure referential integrity: product.category_id exists in categories, order.customer_id exists in customers, order_items.order_id exists in orders, order_items.product_id exists in products.
* Include a short header row and then all rows. For numeric fields, keep sensible ranges (prices $5–$500, stock 0–500, quantity 1–5). Order totals in orders.csv must equal sum(quantity*unit_price) of its items (approximate rounding accepted).
* Only return the CSV contents (no commentary or markdown), separated by clear separators like `--- filename: customers.csv ---` before each CSV.
* Example first few rows for each file would be helpful.
```

## 2. Generate CSVs locally (already done)

```
python generate_synthetic_data.py
```

The script populates `data/customers.csv`, `data/categories.csv`, `data/products.csv`, `data/orders.csv`, and `data/order_items.csv`.

## 3. Prompt & script to ingest into SQLite

Prompt (if you prefer an LLM to write the loader):

```
Write a Python 3 script named `ingest_to_sqlite.py` that:

* Reads `customers.csv`, `categories.csv`, `products.csv`, `orders.csv`, `order_items.csv` from the current folder.
* Creates an SQLite database `ecom.db`.
* Creates the tables with appropriate column types and primary keys and foreign keys.
* Loads CSV data into the tables using `pandas` `read_csv` and `to_sql` or `sqlite3` executemany, ensuring numeric types are correct.
* Validates that the sum of order_items per order matches `orders.total_amount` and prints mismatches if any.
* Uses only standard libraries plus `pandas` (you may include `sqlalchemy` if needed).
```

The included `ingest_to_sqlite.py` already satisfies the prompt. Run:

```
pip install pandas
python ingest_to_sqlite.py
```

It will create (or update) `ecom.db` in the repo root.

## 4. SQL JOIN report (prompt + query)

Prompt for an LLM:

```
Write a single SQL query (SQLite-compatible) that:

* Returns each order with: `order_id`, `order_date`, `status`, `customer_id`, `customer_name` (first + last), `customer_email`, `total_amount` (from orders), `computed_total` (sum of order_items.quantity * unit_price), `num_items` (total quantity), and `top_category` (the category_name with highest spend in that order).
* If multiple categories tie for top spend in an order, pick any.
* Use appropriate GROUP BY and subqueries or window functions (note: SQLite version might not support all window features; prefer subquery approach).
* Ensure `computed_total` uses two decimal places.
```

Saved query (`sql/order_report.sql`):

```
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
```

Run it with `sqlite3 ecom.db < sql/order_report.sql` or inside Python/DB tool of choice.

## 5. Prompt to export the JOIN result as CSV

```
Using the CSV files `customers.csv`, `categories.csv`, `products.csv`, `orders.csv`, and `order_items.csv` (schemas as described), run the following SQL (include the SQL after this sentence). Return the query result as a CSV with header row, and exactly one block containing CSV only (no commentary). If any computed totals differ between `orders.total_amount` and `computed_total`, include both columns so mismatches are visible.
```

Paste the query from section 4 after that instruction to have an LLM emit a ready-to-download CSV of the result set.

## 6. GitHub push checklist

```
cd path/to/ecom-demo
git init
git add .
git commit -m "Initial commit: synthetic ecom data + ingestion + SQL examples"
git remote add origin https://github.com/YOUR-GITHUB-USERNAME/REPO-NAME.git
git branch -M main
git push -u origin main
```

## 7. Ready-to-share zip

`package/ecom-demo-sample.zip` bundles:

- `data/*.csv`
- `ingest_to_sqlite.py`
- `sql/order_report.sql`
- `README.md`

Unzip and run the ingestion + SQL steps immediately.
