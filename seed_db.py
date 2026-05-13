"""
Run this once to create a sample SQLite database for testing.
    python seed_db.py
"""
import sqlite3

conn = sqlite3.connect("database.db")
cur = conn.cursor()

cur.executescript("""
CREATE TABLE IF NOT EXISTS customers (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT    NOT NULL,
    email      TEXT    UNIQUE NOT NULL,
    country    TEXT    NOT NULL,
    joined_at  TEXT    NOT NULL   -- ISO-8601 date
);

CREATE TABLE IF NOT EXISTS products (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name     TEXT    NOT NULL,
    category TEXT    NOT NULL,
    price    REAL    NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    product_id  INTEGER NOT NULL REFERENCES products(id),
    quantity    INTEGER NOT NULL DEFAULT 1,
    ordered_at  TEXT    NOT NULL   -- ISO-8601 date
);
""")

cur.executemany(
    "INSERT OR IGNORE INTO customers (name, email, country, joined_at) VALUES (?,?,?,?)",
    [
        ("Alice Johnson",  "alice@example.com",  "USA",     "2023-01-15"),
        ("Bob Smith",      "bob@example.com",    "UK",      "2023-03-22"),
        ("Clara Diaz",     "clara@example.com",  "Spain",   "2023-06-01"),
        ("David Lee",      "david@example.com",  "Canada",  "2023-07-19"),
        ("Eva Müller",     "eva@example.com",    "Germany", "2024-01-05"),
        ("Frank Tanaka",   "frank@example.com",  "Japan",   "2024-02-14"),
        ("Grace Okafor",   "grace@example.com",  "Nigeria", "2024-03-30"),
        ("Hiro Sato",      "hiro@example.com",   "Japan",   "2024-04-10"),
    ],
)

cur.executemany(
    "INSERT OR IGNORE INTO products (name, category, price) VALUES (?,?,?)",
    [
        ("Wireless Mouse",      "Electronics",  29.99),
        ("Mechanical Keyboard", "Electronics",  89.99),
        ("USB-C Hub",           "Electronics",  49.99),
        ("Desk Lamp",           "Home Office",  39.99),
        ("Notebook (A5)",       "Stationery",    8.99),
        ("Pen Set",             "Stationery",    5.99),
        ("Standing Desk",       "Furniture",   349.00),
        ("Monitor Stand",       "Furniture",    59.99),
    ],
)

cur.executemany(
    "INSERT INTO orders (customer_id, product_id, quantity, ordered_at) VALUES (?,?,?,?)",
    [
        (1, 1, 1, "2024-01-10"),
        (1, 3, 2, "2024-02-05"),
        (2, 2, 1, "2024-02-20"),
        (3, 4, 1, "2024-03-01"),
        (3, 5, 3, "2024-03-15"),
        (4, 7, 1, "2024-03-22"),
        (5, 1, 1, "2024-04-01"),
        (5, 8, 1, "2024-04-01"),
        (6, 2, 1, "2024-04-15"),
        (7, 6, 2, "2024-04-20"),
        (8, 3, 1, "2024-05-01"),
        (1, 7, 1, "2024-05-10"),
        (2, 5, 5, "2024-05-18"),
        (4, 1, 2, "2024-06-01"),
        (6, 4, 1, "2024-06-10"),
    ],
)

conn.commit()
conn.close()
print("database.db created with sample data.")
