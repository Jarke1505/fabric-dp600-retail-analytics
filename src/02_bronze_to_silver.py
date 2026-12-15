from datetime import datetime
from pathlib import Path
from deltalake import DeltaTable, write_deltalake
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw_landing"
BRONZE_DIR = BASE_DIR / "data" / "bronze"
SILVER_DIR = BASE_DIR / "data" / "silver"


def load_bronze() -> None:
    BRONZE_DIR.mkdir(parents=True, exist_ok=True)

    cust_01 = pd.read_csv(RAW_DIR / "batch_01" / "customers_01.csv")
    cust_02 = pd.read_csv(RAW_DIR / "batch_02" / "customers_02.csv")
    customers_raw = pd.concat([cust_01, cust_02], ignore_index=True)

    products_raw = pd.read_csv(RAW_DIR / "batch_01" / "products_01.csv")

    ord_01 = pd.read_csv(RAW_DIR / "batch_01" / "orders_01.csv")
    ord_02 = pd.read_csv(RAW_DIR / "batch_02" / "orders_02.csv")
    orders_raw = pd.concat([ord_01, ord_02], ignore_index=True)

    write_deltalake(str(BRONZE_DIR / "bronze_customers"), customers_raw, mode="overwrite")
    write_deltalake(str(BRONZE_DIR / "bronze_products"), products_raw, mode="overwrite")
    write_deltalake(str(BRONZE_DIR / "bronze_orders"), orders_raw, mode="overwrite")


def build_silver_products() -> None:
    df = DeltaTable(str(BRONZE_DIR / "bronze_products")).to_pandas()
    df = df.drop_duplicates(subset=["product_id"]).copy()
    df["unit_price"] = df["unit_price"].astype(float)
    write_deltalake(str(SILVER_DIR / "silver_products"), df, mode="overwrite")


def build_silver_orders() -> None:
    df = DeltaTable(str(BRONZE_DIR / "bronze_orders")).to_pandas()
    df["order_timestamp"] = pd.to_datetime(df["order_timestamp"])
    df["quantity"] = df["quantity"].astype(int)
    df["unit_price"] = df["unit_price"].astype(float)

    # Deduplicate by order_id keeping latest timestamp
    df = (
        df.sort_values("order_timestamp")
        .drop_duplicates(subset=["order_id"], keep="last")
        .reset_index(drop=True)
    )
    df["line_total"] = (df["quantity"] * df["unit_price"]).round(2)
    write_deltalake(str(SILVER_DIR / "silver_orders"), df, mode="overwrite")


def build_silver_customers_scd2() -> None:
    df = DeltaTable(str(BRONZE_DIR / "bronze_customers")).to_pandas()
    df["loyalty_tier"] = df["loyalty_tier"].fillna("Bronze")
    df["updated_at"] = pd.to_datetime(df["updated_at"])

    # Remove exact duplicate rows first
    df = df.drop_duplicates(
        subset=["customer_id", "city", "region", "loyalty_tier", "updated_at"]
    ).sort_values(["customer_id", "updated_at"]).reset_index(drop=True)

    rows = []
    far_future = datetime(9999, 12, 31, 23, 59, 59)

    for _, grp in df.groupby("customer_id", sort=False):
        grp = grp.reset_index(drop=True)
        for idx, r in grp.iterrows():
            is_last = idx == len(grp) - 1
            next_ts = grp.loc[idx + 1, "updated_at"] if not is_last else far_future
            rows.append(
                {
                    "customer_id": r["customer_id"],
                    "full_name": r["full_name"],
                    "email": r["email"],
                    "city": r["city"],
                    "region": r["region"],
                    "loyalty_tier": r["loyalty_tier"],
                    "effective_from": r["updated_at"],
                    "effective_to": next_ts,
                    "is_current": bool(is_last),
                }
            )

    scd2_df = pd.DataFrame(rows)
    write_deltalake(str(SILVER_DIR / "silver_customers"), scd2_df, mode="overwrite")


def main() -> None:
    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    load_bronze()
    build_silver_products()
    build_silver_orders()
    build_silver_customers_scd2()
    print("Bronze and Silver Delta tables created successfully.")


if __name__ == "__main__":
    main()
