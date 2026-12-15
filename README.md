# Fabric DP-600 Retail Analytics (Finnish Retail)

Local Medallion Lakehouse and Star Schema practice project modeled after Microsoft Fabric (DP-600) data engineering patterns using **Python**, **Delta Lake (`deltalake`)**, **Pandas**, **DuckDB**, and **Matplotlib** on synthetic Finnish retail data.

## Architecture (Medallion + Star Schema)

- `data/raw_landing` - incoming batch CSV files (`batch_01`, `batch_02`: customers, products, orders)
- `data/bronze` - raw Delta tables (`bronze_customers`, `bronze_products`, `bronze_orders`)
- `data/silver` - cleaned and conformed Delta tables (`silver_customers` with **SCD Type 2** history tracking, deduplicated `silver_orders` and `silver_products`)
- `data/gold` - analytics-ready **Star Schema** Delta tables:
  - `FactOrders` (`order_id`, `customer_sk`, `product_sk`, `date_key`, `quantity`, `unit_price`, `line_total`, `delivery_status`)
  - `DimCustomer` (current customer attributes with surrogate key `customer_sk`)
  - `DimProduct` (product catalog and categories with surrogate key `product_sk`)
  - `DimDate` (calendar dimension keyed by `YYYYMMDD`)

## Visual Overview

![Finnish Retail Gold Star Schema Overview](reports/retail_overview.png)

## Repository Structure

- `src/` - Python pipeline and visualization scripts (`01_generate_data.py`, `02_bronze_to_silver.py`, `03_silver_to_gold.py` with Gold Star Schema build and DuckDB SQL validation, `04_visualize_gold.py` for chart generation)
- `reports/` - generated visual charts (`retail_overview.png`)
- `sql/` - SQL validation queries (`validation_queries.sql`) for Star Schema integrity and metrics
- `semantic_model/` - Direct Lake semantic model specification (`model_spec.md`) and DAX measures (`measures.dax`)
- `kql/` - Eventhouse / Real-Time Intelligence KQL queries (`retail_realtime_queries.kql`)
- `.gitignore` - excludes local virtual environment (`.venv/`) and generated data (`data/`)

## Validation Highlights (DuckDB)

- Verified **120** fact rows with **0** null foreign keys across `customer_sk`, `product_sk`, and `date_key`.
- Top cities by revenue: Tampere, Helsinki, Turku, Kerava, Espoo, Vantaa, Oulu.
- Top categories by revenue: Furniture, Kitchen, Outdoor, Textiles, Home & Living.

## Local Setup & Run

- Create and activate virtual environment: `python -m venv .venv` and `.\.venv\Scripts\Activate.ps1`
- Install dependencies: `pip install -r requirements.txt`
- Run the full pipeline and visualization:
  - `python .\src\01_generate_data.py`
  - `python .\src\02_bronze_to_silver.py`
  - `python .\src\03_silver_to_gold.py`
  - `python .\src\04_visualize_gold.py`

## Future Enhancements (DP-600)

- Connect pipelines, SQL checks, Direct Lake semantic model, and Eventhouse KQL queries directly to a Microsoft Fabric workspace.
- Add automated data quality assertions and CI checks for SQL and Python scripts.
