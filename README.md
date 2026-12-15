# Fabric DP-600 Retail Analytics (Finnish Retail)

Local Medallion Lakehouse and Star Schema practice project modeled after Microsoft Fabric (DP-600) data engineering patterns using **Python**, **Delta Lake (`deltalake`)**, **Pandas**, and **DuckDB**.

## Architecture (Medallion + Star Schema)

- `data/raw_landing` — incoming batch CSV files (`batch_01`, `batch_02`: customers, products, orders)
- `data/bronze` — raw Delta tables (`bronze_customers`, `bronze_products`, `bronze_orders`)
- `data/silver` — cleaned and conformed Delta tables (`silver_customers` with **SCD Type 2** history tracking, deduplicated `silver_orders` and `silver_products`)
- `data/gold` — analytics-ready **Star Schema** Delta tables:
  - `FactOrders` (`order_id`, `customer_sk`, `product_sk`, `date_key`, `quantity`, `unit_price`, `line_total`, `delivery_status`)
  - `DimCustomer` (current customer attributes with surrogate key `customer_sk`)
  - `DimProduct` (product catalog and categories with surrogate key `product_sk`)
  - `DimDate` (calendar dimension keyed by `YYYYMMDD`)

## Validation Highlights (DuckDB)

- Verified **120** fact rows with **0** null foreign keys across `customer_sk`, `product_sk`, and `date_key`.
- Top cities by revenue: Tampere, Helsinki, Turku, Kerava, Espoo, Vantaa, Oulu.
- Top categories by revenue: Furniture, Kitchen, Outdoor, Textiles, Home & Living.

## Next Steps (DP-600 & GitHub)

- Save reusable SQL validation scripts in `sql/`
- Document Star Schema relationships, Direct Lake design, and DAX measures in `semantic_model/`
- Add Real-Time Intelligence / Eventhouse KQL queries in `kql/`
