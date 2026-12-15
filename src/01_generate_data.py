from datetime import datetime, timedelta
from pathlib import Path
import random
import pandas as pd
from faker import Faker

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw_landing"

CITIES = [
    ("Helsinki", "Uusimaa"),
    ("Espoo", "Uusimaa"),
    ("Vantaa", "Uusimaa"),
    ("Kerava", "Uusimaa"),
    ("Tampere", "Pirkanmaa"),
    ("Turku", "Varsinais-Suomi"),
    ("Oulu", "North Ostrobothnia"),
]

PRODUCTS = [
    ("PRD-01", "Nordic Oak Desk", "Furniture", 249.00),
    ("PRD-02", "Sauna Cedar Bucket", "Home & Living", 59.50),
    ("PRD-03", "Helsinki Wool Throw", "Textiles", 89.00),
    ("PRD-04", "Karelian Coffee Maker", "Kitchen", 129.00),
    ("PRD-05", "Turku Ceramic Mug Set", "Kitchen", 34.00),
    ("PRD-06", "Oulu Trail Backpack", "Outdoor", 95.00),
]


def generate_batch_01(fake: Faker, rng: random.Random) -> None:
    batch_dir = RAW_DIR / "batch_01"
    batch_dir.mkdir(parents=True, exist_ok=True)

    customers = []
    for i in range(1, 26):
        city, region = rng.choice(CITIES)
        customers.append(
            {
                "customer_id": f"CUST-{i:04d}",
                "full_name": fake.name(),
                "email": fake.email(),
                "city": city,
                "region": region,
                "loyalty_tier": rng.choice(["Bronze", "Silver", "Gold"]),
                "updated_at": "2026-11-01 09:00:00",
            }
        )

    # Introduce missing loyalty_tier and a duplicate customer row for DP-600 data quality practice
    customers[2]["loyalty_tier"] = None
    customers.append(customers[0].copy())

    products_df = pd.DataFrame(
        PRODUCTS, columns=["product_id", "product_name", "category", "unit_price"]
    )

    orders = []
    base_date = datetime(2026, 11, 1, 10, 0, 0)
    for idx in range(1, 81):
        cust = customers[rng.randrange(0, 25)]
        prod_id, _, _, unit_price = rng.choice(PRODUCTS)
        qty = rng.choice([1, 1, 2, 3])
        order_ts = base_date + timedelta(hours=rng.randint(0, 120))
        orders.append(
            {
                "order_id": f"ORD-{idx:05d}",
                "customer_id": cust["customer_id"],
                "product_id": prod_id,
                "quantity": qty,
                "unit_price": unit_price,
                "order_timestamp": order_ts.strftime("%Y-%m-%d %H:%M:%S"),
                "delivery_status": rng.choice(["Delivered", "Shipped", "Processing"]),
            }
        )

    # Add a duplicate order row to simulate retry/ingestion duplication
    orders.append(orders[5].copy())

    pd.DataFrame(customers).to_csv(batch_dir / "customers_01.csv", index=False)
    products_df.to_csv(batch_dir / "products_01.csv", index=False)
    pd.DataFrame(orders).to_csv(batch_dir / "orders_01.csv", index=False)


def generate_batch_02(fake: Faker, rng: random.Random) -> None:
    batch_dir = RAW_DIR / "batch_02"
    batch_dir.mkdir(parents=True, exist_ok=True)

    # Updated customers (city/loyalty_tier changes for SCD Type 2) + new customers
    updated_customers = [
        {
            "customer_id": "CUST-0001",
            "full_name": fake.name(),
            "email": fake.email(),
            "city": "Kerava",
            "region": "Uusimaa",
            "loyalty_tier": "Gold",
            "updated_at": "2026-11-10 14:30:00",
        },
        {
            "customer_id": "CUST-0003",
            "full_name": fake.name(),
            "email": fake.email(),
            "city": "Tampere",
            "region": "Pirkanmaa",
            "loyalty_tier": "Silver",
            "updated_at": "2026-11-10 15:00:00",
        },
    ]
    for i in range(26, 31):
        city, region = rng.choice(CITIES)
        updated_customers.append(
            {
                "customer_id": f"CUST-{i:04d}",
                "full_name": fake.name(),
                "email": fake.email(),
                "city": city,
                "region": region,
                "loyalty_tier": rng.choice(["Bronze", "Silver", "Gold"]),
                "updated_at": "2026-11-10 16:00:00",
            }
        )

    orders = []
    base_date = datetime(2026, 11, 8, 9, 0, 0)
    for idx in range(81, 121):
        cust_num = rng.randint(1, 30)
        prod_id, _, _, unit_price = rng.choice(PRODUCTS)
        qty = rng.choice([1, 2, 2, 4])
        order_ts = base_date + timedelta(hours=rng.randint(0, 96))
        orders.append(
            {
                "order_id": f"ORD-{idx:05d}",
                "customer_id": f"CUST-{cust_num:04d}",
                "product_id": prod_id,
                "quantity": qty,
                "unit_price": unit_price,
                "order_timestamp": order_ts.strftime("%Y-%m-%d %H:%M:%S"),
                "delivery_status": rng.choice(["Delivered", "Shipped", "Returned"]),
            }
        )

    pd.DataFrame(updated_customers).to_csv(batch_dir / "customers_02.csv", index=False)
    pd.DataFrame(orders).to_csv(batch_dir / "orders_02.csv", index=False)


def main() -> None:
    fake = Faker("fi_FI")
    Faker.seed(42)
    rng = random.Random(42)

    generate_batch_01(fake, rng)
    generate_batch_02(fake, rng)
    print("Generated batch_01 and batch_02 CSV files in data/raw_landing/")


if __name__ == "__main__":
    main()
