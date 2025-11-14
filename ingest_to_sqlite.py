import pandas as pd
import sqlite3
from decimal import Decimal, ROUND_HALF_UP

FILES = {
    "customers": "data/customers.csv",
    "categories": "data/categories.csv",
    "products": "data/products.csv",
    "orders": "data/orders.csv",
    "order_items": "data/order_items.csv"
}


def load_csvs():
    data = {}
    for key, path in FILES.items():
        data[key] = pd.read_csv(path)
    return data


def create_and_populate(db_path="ecom.db"):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.executescript(
        """
        PRAGMA foreign_keys = ON;
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            first_name TEXT,
            last_name TEXT,
            email TEXT,
            city TEXT,
            state TEXT,
            signup_date TEXT
        );
        CREATE TABLE IF NOT EXISTS categories (
            category_id INTEGER PRIMARY KEY,
            category_name TEXT
        );
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            category_id INTEGER,
            product_name TEXT,
            sku TEXT,
            price REAL,
            stock INTEGER,
            FOREIGN KEY(category_id) REFERENCES categories(category_id)
        );
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            order_date TEXT,
            total_amount REAL,
            status TEXT,
            FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
        );
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            unit_price REAL,
            FOREIGN KEY(order_id) REFERENCES orders(order_id),
            FOREIGN KEY(product_id) REFERENCES products(product_id)
        );
        """
    )
    conn.commit()

    data = load_csvs()
    data["customers"].to_sql("customers", conn, if_exists="append", index=False)
    data["categories"].to_sql("categories", conn, if_exists="append", index=False)
    data["products"].to_sql("products", conn, if_exists="append", index=False)
    data["orders"].to_sql("orders", conn, if_exists="append", index=False)
    data["order_items"].to_sql("order_items", conn, if_exists="append", index=False)

    mismatches = []
    query = """
    SELECT o.order_id, o.total_amount,
           IFNULL(SUM(oi.quantity * oi.unit_price), 0) AS computed_total
    FROM orders o
    LEFT JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY o.order_id
    """

    for order_id, total_amount, computed_total in conn.execute(query).fetchall():
        t = Decimal(str(total_amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        c = Decimal(str(computed_total)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if t != c:
            mismatches.append((order_id, float(t), float(c)))

    if mismatches:
        print("Orders with mismatched totals (order_id, orders.total_amount, sum(order_items)):")
        for mismatch in mismatches:
            print(mismatch)
    else:
        print("All order totals match computed order_items sums.")

    conn.close()


if __name__ == "__main__":
    create_and_populate()
