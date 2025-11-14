import csv
import random
from datetime import datetime, timedelta

random.seed(42)

NUM_CUSTOMERS = 50
NUM_CATEGORIES = 10
NUM_PRODUCTS = 100
NUM_ORDERS = 200

CUSTOMER_NAMES = [
    ("Alice", "Johnson"), ("Bob", "Smith"), ("Carol", "Davis"), ("David", "Martin"),
    ("Eva", "Lopez"), ("Frank", "Miller"), ("Grace", "Lee"), ("Henry", "Wilson"),
    ("Isabella", "Clark"), ("Jack", "Hall"), ("Karen", "Young"), ("Liam", "King"),
    ("Mia", "Wright"), ("Noah", "Green"), ("Olivia", "Baker"), ("Paul", "Adams"),
    ("Quinn", "Nelson"), ("Ruby", "Carter"), ("Samuel", "Mitchell"), ("Tara", "Perez"),
    ("Uma", "Roberts"), ("Victor", "Turner"), ("Wendy", "Phillips"), ("Xavier", "Campbell"),
    ("Yara", "Parker"), ("Zane", "Evans")
]

CITIES = [
    ("New York", "NY"), ("San Francisco", "CA"), ("Austin", "TX"), ("Seattle", "WA"),
    ("Chicago", "IL"), ("Denver", "CO"), ("Miami", "FL"), ("Boston", "MA"),
    ("Portland", "OR"), ("Atlanta", "GA"), ("Phoenix", "AZ"), ("Charlotte", "NC"),
    ("Nashville", "TN"), ("Cleveland", "OH"), ("Kansas City", "MO"), ("Las Vegas", "NV"),
    ("Philadelphia", "PA"), ("Detroit", "MI"), ("Minneapolis", "MN"), ("Raleigh", "NC")
]

CATEGORIES = [
    "Electronics", "Home & Garden", "Clothing", "Sports & Outdoors", "Beauty",
    "Automotive", "Toys", "Books", "Office Supplies", "Pet Supplies"
]

PRODUCT_ADJECTIVES = [
    "Premium", "Eco", "Smart", "Deluxe", "Compact", "Advanced", "Classic", "Modern",
    "Wireless", "Portable"
]

STATUSES = ["placed", "shipped", "delivered", "cancelled"]


def daterange(start_days_ago=730):
    base = datetime(2023, 1, 1)
    return base + timedelta(days=random.randint(0, start_days_ago))


def generate_customers():
    rows = []
    for cid in range(1, NUM_CUSTOMERS + 1):
        first, last = random.choice(CUSTOMER_NAMES)
        city, state = random.choice(CITIES)
        signup = daterange().strftime("%Y-%m-%d")
        email = f"{first.lower()}.{last.lower()}{cid}@example.com"
        rows.append([
            cid, first, last, email, city, state, signup
        ])
    return rows


def generate_categories():
    rows = []
    for idx, name in enumerate(CATEGORIES, start=1):
        rows.append([idx, name])
    return rows


def generate_products():
    rows = []
    for pid in range(1, NUM_PRODUCTS + 1):
        category_id = random.randint(1, NUM_CATEGORIES)
        name = f"{random.choice(PRODUCT_ADJECTIVES)} {CATEGORIES[category_id - 1]} Item {pid}"
        sku = f"SKU{pid:05d}"
        price = round(random.uniform(5, 500), 2)
        stock = random.randint(0, 500)
        rows.append([pid, category_id, name, sku, price, stock])
    return rows


def generate_orders_and_items(products):
    orders = []
    order_items = []
    order_item_id = 1
    for oid in range(1, NUM_ORDERS + 1):
        customer_id = random.randint(1, NUM_CUSTOMERS)
        order_date = daterange(365).strftime("%Y-%m-%d")
        status = random.choices(STATUSES, weights=[0.25, 0.35, 0.35, 0.05])[0]
        num_line_items = random.randint(1, 4)
        line_total = 0
        items = []
        for _ in range(num_line_items):
            product = random.randint(1, NUM_PRODUCTS)
            product_price = products[product - 1][4]
            quantity = random.randint(1, 5)
            unit_price = round(product_price * random.uniform(0.9, 1.1), 2)
            total = round(quantity * unit_price, 2)
            line_total += total
            items.append([
                order_item_id, oid, product, quantity, unit_price
            ])
            order_item_id += 1
        total_amount = round(line_total, 2)
        orders.append([oid, customer_id, order_date, total_amount, status])
        order_items.extend(items)
    return orders, order_items


def write_csv(filename, header, rows):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    customers = generate_customers()
    categories = generate_categories()
    products = generate_products()
    orders, order_items = generate_orders_and_items(products)

    write_csv("data/customers.csv", [
        "customer_id", "first_name", "last_name", "email", "city", "state", "signup_date"
    ], customers)
    write_csv("data/categories.csv", [
        "category_id", "category_name"
    ], categories)
    write_csv("data/products.csv", [
        "product_id", "category_id", "product_name", "sku", "price", "stock"
    ], products)
    write_csv("data/orders.csv", [
        "order_id", "customer_id", "order_date", "total_amount", "status"
    ], orders)
    write_csv("data/order_items.csv", [
        "order_item_id", "order_id", "product_id", "quantity", "unit_price"
    ], order_items)


if __name__ == "__main__":
    main()
