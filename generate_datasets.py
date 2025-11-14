"""
Generate synthetic e-commerce CSV datasets with consistent foreign keys.
"""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd


def random_date(start: datetime, end: datetime) -> datetime:
    """Return a random datetime between start and end."""
    delta = end - start
    return start + timedelta(seconds=random.randrange(int(delta.total_seconds())))


def main() -> None:
    random.seed(42)
    np.random.seed(42)

    output_dir = Path(".")

    num_customers = 150
    num_products = 120
    num_orders = 200

    loyalty_tiers = ["Bronze", "Silver", "Gold", "Platinum"]
    payment_methods = ["Credit Card", "PayPal", "Gift Card", "Bank Transfer"]
    order_statuses = ["Processing", "Shipped", "Delivered", "Returned"]
    fulfillment_statuses = ["Pending", "Picking", "Packed", "Shipped", "Delivered"]
    shipping_methods = ["Standard", "Expedited", "Overnight"]
    currencies = ["USD", "USD", "USD", "CAD", "EUR"]  # bias toward USD

    cities = [
        ("New York", "NY", "USA", "10001"),
        ("Los Angeles", "CA", "USA", "90001"),
        ("Chicago", "IL", "USA", "60601"),
        ("Houston", "TX", "USA", "77001"),
        ("Phoenix", "AZ", "USA", "85001"),
        ("Toronto", "ON", "Canada", "M5H"),
        ("Vancouver", "BC", "Canada", "V5K"),
        ("London", "ENG", "UK", "EC1A"),
        ("Manchester", "ENG", "UK", "M1"),
        ("Berlin", "BE", "Germany", "10115"),
    ]

    categories = {
        "Electronics": ["Laptops", "Smartphones", "Accessories", "Audio"],
        "Home": ["Kitchen", "Decor", "Furniture"],
        "Fashion": ["Men", "Women", "Kids", "Accessories"],
        "Outdoors": ["Camping", "Fitness", "Cycling"],
        "Beauty": ["Skincare", "Makeup", "Fragrance"],
    }

    # Customers
    customers = []
    for customer_id in range(1, num_customers + 1):
        first_name = f"Customer{customer_id}"
        last_name = random.choice(["Smith", "Johnson", "Williams", "Brown", "Jones", "Davis", "Garcia"])
        email = f"{first_name.lower()}.{last_name.lower()}{customer_id}@example.com"
        phone = f"+1-555-{customer_id:04d}"
        signup_date = datetime(2020, 1, 1) + timedelta(days=random.randint(0, 1000))
        city, state, country, postal = random.choice(cities)
        customers.append(
            {
                "customer_id": customer_id,
                "first_name": first_name,
                "last_name": last_name,
                "email": email,
                "phone": phone,
                "signup_date": signup_date.date().isoformat(),
                "loyalty_tier": random.choice(loyalty_tiers),
                "city": city,
                "state": state,
                "country": country,
                "postal_code": postal,
            }
        )

    customers_df = pd.DataFrame(customers)

    # Products
    products = []
    for product_id in range(1, num_products + 1):
        category = random.choice(list(categories.keys()))
        subcategory = random.choice(categories[category])
        base_price = round(random.uniform(5, 500), 2)
        products.append(
            {
                "product_id": product_id,
                "sku": f"SKU-{product_id:04d}",
                "name": f"{subcategory} Item {product_id}",
                "category": category,
                "subcategory": subcategory,
                "price": base_price,
                "currency": random.choice(currencies),
                "stock_qty": random.randint(0, 1000),
                "is_active": random.choice([0, 1]),
            }
        )

    products_df = pd.DataFrame(products)

    # Orders, order items, payments
    order_records = []
    order_item_records = []
    payment_records = []

    order_item_id = 1
    now = datetime.now()
    start_date = now - timedelta(days=365)

    for order_id in range(1, num_orders + 1):
        customer_id = random.randint(1, num_customers)
        order_dt = random_date(start_date, now)
        order_status = random.choices(order_statuses, weights=[4, 3, 6, 1])[0]
        shipping_method = random.choice(shipping_methods)
        shipping_cost = round(random.uniform(0, 25), 2)
        currency = random.choice(currencies)

        customer_row = customers_df.loc[customers_df["customer_id"] == customer_id].iloc[0]
        order_city = customer_row["city"]
        order_state = customer_row["state"]
        order_country = customer_row["country"]

        num_items = random.randint(1, 5)
        order_subtotal = 0.0
        used_products = random.sample(range(1, num_products + 1), k=num_items)

        for product_id in used_products:
            product_row = products_df.loc[products_df["product_id"] == product_id].iloc[0]
            quantity = random.randint(1, 4)
            unit_price = round(product_row["price"] * random.uniform(0.9, 1.1), 2)
            line_total = round(quantity * unit_price, 2)
            order_subtotal += line_total

            order_item_records.append(
                {
                    "order_item_id": order_item_id,
                    "order_id": order_id,
                    "product_id": product_id,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "line_total": line_total,
                    "fulfillment_status": random.choice(fulfillment_statuses),
                }
            )
            order_item_id += 1

        order_total = round(order_subtotal + shipping_cost, 2)

        order_records.append(
            {
                "order_id": order_id,
                "customer_id": customer_id,
                "order_date": order_dt.isoformat(timespec="seconds"),
                "status": order_status,
                "shipping_method": shipping_method,
                "shipping_cost": shipping_cost,
                "order_total": order_total,
                "currency": currency,
                "city": order_city,
                "state": order_state,
                "country": order_country,
            }
        )

        payment_status = "Completed" if order_status in {"Delivered", "Shipped"} else random.choice(
            ["Pending", "Completed", "Failed"]
        )
        payment_method = random.choice(payment_methods)

        payment_records.append(
            {
                "payment_id": order_id,
                "order_id": order_id,
                "payment_date": (order_dt + timedelta(hours=random.randint(1, 72))).isoformat(timespec="seconds"),
                "payment_method": payment_method,
                "amount": order_total,
                "currency": currency,
                "transaction_status": payment_status,
            }
        )

    orders_df = pd.DataFrame(order_records)
    order_items_df = pd.DataFrame(order_item_records)
    payments_df = pd.DataFrame(payment_records)

    datasets = {
        "customers.csv": customers_df,
        "products.csv": products_df,
        "orders.csv": orders_df,
        "order_items.csv": order_items_df,
        "payments.csv": payments_df,
    }

    for filename, df in datasets.items():
        output_path = output_dir / filename
        df.to_csv(output_path, index=False)
        print(f"Wrote {len(df):4d} rows to {output_path}")


if __name__ == "__main__":
    main()

