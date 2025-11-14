"""
Load generated CSV datasets into a SQLite database with proper schemas.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Dict, List

import pandas as pd


def create_tables(connection: sqlite3.Connection) -> None:
    """Create tables if they do not already exist."""
    table_statements: List[str] = [
        """
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            signup_date TEXT,
            loyalty_tier TEXT,
            city TEXT,
            state TEXT,
            country TEXT,
            postal_code TEXT
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            sku TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            category TEXT,
            subcategory TEXT,
            price REAL NOT NULL,
            currency TEXT NOT NULL,
            stock_qty INTEGER,
            is_active INTEGER DEFAULT 1
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            status TEXT,
            shipping_method TEXT,
            shipping_cost REAL,
            order_total REAL,
            currency TEXT NOT NULL,
            city TEXT,
            state TEXT,
            country TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            line_total REAL NOT NULL,
            fulfillment_status TEXT,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            payment_date TEXT NOT NULL,
            payment_method TEXT,
            amount REAL NOT NULL,
            currency TEXT NOT NULL,
            transaction_status TEXT,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        );
        """,
    ]

    cursor = connection.cursor()
    for statement in table_statements:
        cursor.execute(statement)
    connection.commit()


def load_csv(connection: sqlite3.Connection, table: str, csv_path: Path) -> None:
    """Load a CSV file into the specified table."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing CSV file: {csv_path}")

    df = pd.read_csv(csv_path)
    if df.empty:
        print(f"Skipping {table}: CSV is empty")
        return

    placeholders = ", ".join(["?"] * len(df.columns))
    columns = ", ".join(df.columns)
    insert_sql = f"INSERT OR REPLACE INTO {table} ({columns}) VALUES ({placeholders})"

    cursor = connection.cursor()
    cursor.executemany(insert_sql, df.itertuples(index=False, name=None))
    print(f"Inserted {cursor.rowcount} rows into {table}")


def main() -> None:
    db_path = Path("ecommerce.db")
    csv_map: Dict[str, Path] = {
        "customers": Path("customers.csv"),
        "products": Path("products.csv"),
        "orders": Path("orders.csv"),
        "order_items": Path("order_items.csv"),
        "payments": Path("payments.csv"),
    }

    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        create_tables(conn)

        load_order = ["customers", "products", "orders", "order_items", "payments"]
        for table_name in load_order:
            load_csv(conn, table_name, csv_map[table_name])

        conn.commit()
        print(f"Data successfully loaded into {db_path}")
    except Exception as exc:
        if conn is not None:
            conn.rollback()
        raise RuntimeError("Failed to load data into SQLite") from exc
    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    main()

