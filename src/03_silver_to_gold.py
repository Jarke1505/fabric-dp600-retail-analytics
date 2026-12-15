from pathlib import Path
import duckdb
import pandas as pd
from deltalake import DeltaTable
from deltalake.writer import write_deltalake

SILVER_DIR = Path("data/silver")
GOLD_DIR = Path("data/gold")


def build_dim_customer() -> pd.DataFrame:
    df = DeltaTable(str(SILVER_DIR / "silver_customers")).to_pandas(engine="datafusion")
    current_df = df[df["is_current"] == True].copy()
    current_df = current_df.sort_values("customer_id").reset_index(drop=True)
    current_df.insert(0, "customer_sk", range(1, len(current_df) + 1))

    dim_customer = current_df[
        [
            "customer_sk",
            "customer_id",
            "full_name",
            "email",
            "city",
            "region",
            "loyalty_tier",
        ]
    ]
    write_deltalake(
        str(GOLD_DIR / "DimCustomer"),
        dim_customer,
        mode="overwrite",
        schema_mode="overwrite",
    )
    return dim_customer


def build_dim_product() -> pd.DataFrame:
    df = DeltaTable(str(SILVER_DIR / "silver_products")).to_pandas(engine="datafusion")
    df = df.sort_values("product_id").reset_index(drop=True)
    df.insert(0, "product_sk", range(1, len(df) + 1))

    keep_cols = [c for c in ["product_sk", "product_id", "product_name", "category", "unit_price"] if c in df.columns]
    dim_product = df[keep_cols]
    write_deltalake(
        str(GOLD_DIR / "DimProduct"),
        dim_product,
        mode="overwrite",
        schema_mode="overwrite",
    )
    return dim_product


def build_dim_date(orders_df: pd.DataFrame) -> pd.DataFrame:
    ts = pd.to_datetime(orders_df["order_timestamp"])
    min_date = ts.min().normalize()
    max_date = ts.max().normalize()

    dates = pd.date_range(start=min_date, end=max_date, freq="D")
    dim_date = pd.DataFrame({"full_date": dates})
    dim_date["date_key"] = dim_date["full_date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["year"] = dim_date["full_date"].dt.year
    dim_date["quarter"] = dim_date["full_date"].dt.quarter
    dim_date["month"] = dim_date["full_date"].dt.month
    dim_date["month_name"] = dim_date["full_date"].dt.month_name()
    dim_date["day"] = dim_date["full_date"].dt.day
    dim_date["day_name"] = dim_date["full_date"].dt.day_name()

    dim_date = dim_date[
        ["date_key", "full_date", "year", "quarter", "month", "month_name", "day", "day_name"]
    ]
    write_deltalake(
        str(GOLD_DIR / "DimDate"),
        dim_date,
        mode="overwrite",
        schema_mode="overwrite",
    )
    return dim_date


def build_fact_orders(
    orders_df: pd.DataFrame,
    dim_customer: pd.DataFrame,
    dim_product: pd.DataFrame,
) -> pd.DataFrame:
    df = orders_df.copy()
    df["date_key"] = pd.to_datetime(df["order_timestamp"]).dt.strftime("%Y%m%d").astype(int)

    df = df.merge(
        dim_customer[["customer_sk", "customer_id"]],
        on="customer_id",
        how="left",
    )
    df = df.merge(
        dim_product[["product_sk", "product_id"]],
        on="product_id",
        how="left",
    )

    if "line_total" not in df.columns:
        df["line_total"] = (df["quantity"] * df["unit_price"]).round(2)

    fact_orders = df[
        [
            "order_id",
            "customer_sk",
            "product_sk",
            "date_key",
            "quantity",
            "unit_price",
            "line_total",
            "delivery_status",
        ]
    ].sort_values("order_id").reset_index(drop=True)

    write_deltalake(
        str(GOLD_DIR / "FactOrders"),
        fact_orders,
        mode="overwrite",
        schema_mode="overwrite",
    )
    return fact_orders


def run_sql_validation() -> None:
    sql_path = Path("sql/validation_queries.sql")
    if not sql_path.exists():
        return

    sql_text = sql_path.read_text(encoding="utf-8")
    con = duckdb.connect()
    statements = [s.strip() for s in sql_text.split(";") if s.strip()]
    for idx, stmt in enumerate(statements, start=1):
        print(f"\n--- Validation Query #{idx} ---")
        print(con.execute(stmt).fetchdf().to_string(index=False))


def main() -> None:
    GOLD_DIR.mkdir(parents=True, exist_ok=True)
    orders_df = DeltaTable(str(SILVER_DIR / "silver_orders")).to_pandas(engine="datafusion")

    dim_customer = build_dim_customer()
    dim_product = build_dim_product()
    build_dim_date(orders_df)
    build_fact_orders(orders_df, dim_customer, dim_product)

    print("Gold Star Schema tables created successfully.")
    run_sql_validation()


if __name__ == "__main__":
    main()
