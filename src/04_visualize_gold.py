from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
from deltalake import DeltaTable

GOLD_DIR = Path("data/gold")
OUT_PATH = Path("reports/retail_overview.png")


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    fact = DeltaTable(str(GOLD_DIR / "FactOrders")).to_pandas(engine="datafusion")
    cust = DeltaTable(str(GOLD_DIR / "DimCustomer")).to_pandas(engine="datafusion")
    prod = DeltaTable(str(GOLD_DIR / "DimProduct")).to_pandas(engine="datafusion")
    dim_date = DeltaTable(str(GOLD_DIR / "DimDate")).to_pandas(engine="datafusion")

    df = (
        fact.merge(cust, on="customer_sk", how="left")
        .merge(prod, on="product_sk", how="left", suffixes=("", "_prod"))
        .merge(dim_date, on="date_key", how="left")
    )

    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle("Finnish Retail — Gold Star Schema Overview", fontsize=15, fontweight="bold")

    # 1. Revenue by city
    by_city = df.groupby("city", as_index=False)["line_total"].sum().sort_values("line_total", ascending=True)
    axes[0, 0].barh(by_city["city"], by_city["line_total"], color="#2563eb")
    axes[0, 0].set_title("Revenue by City")
    axes[0, 0].set_xlabel("Revenue")
    axes[0, 0].grid(axis="x", linestyle="--", alpha=0.4)

    # 2. Revenue by category
    by_cat = df.groupby("category", as_index=False)["line_total"].sum().sort_values("line_total", ascending=True)
    axes[0, 1].barh(by_cat["category"], by_cat["line_total"], color="#0d9488")
    axes[0, 1].set_title("Revenue by Category")
    axes[0, 1].set_xlabel("Revenue")
    axes[0, 1].grid(axis="x", linestyle="--", alpha=0.4)

    # 3. Revenue by delivery status
    by_status = df.groupby("delivery_status", as_index=False)["line_total"].sum().sort_values("line_total", ascending=False)
    axes[1, 0].bar(by_status["delivery_status"], by_status["line_total"], color="#d97706")
    axes[1, 0].set_title("Revenue by Delivery Status")
    axes[1, 0].set_ylabel("Revenue")
    axes[1, 0].tick_params(axis="x", rotation=15)
    axes[1, 0].grid(axis="y", linestyle="--", alpha=0.4)

    # 4. Daily revenue trend
    df["full_date"] = pd.to_datetime(df["full_date"])
    by_date = df.groupby("full_date", as_index=False)["line_total"].sum().sort_values("full_date")
    axes[1, 1].plot(by_date["full_date"], by_date["line_total"], marker="o", linewidth=2, color="#7c3aed")
    axes[1, 1].set_title("Daily Revenue Trend")
    axes[1, 1].set_ylabel("Revenue")
    axes[1, 1].tick_params(axis="x", rotation=25)
    axes[1, 1].grid(True, linestyle="--", alpha=0.4)

    plt.tight_layout(rect=[0, 0.02, 1, 0.95])
    plt.savefig(OUT_PATH, dpi=150)
    print(f"Saved chart to {OUT_PATH}")


if __name__ == "__main__":
    main()
