# Semantic Model Specification (Direct Lake / DP-600)

## Tables & Roles

- **Fact Table**: `FactOrders` (`order_id`, `customer_sk`, `product_sk`, `date_key`, `order_timestamp`, `delivery_status`, `quantity`, `unit_price`, `line_total`)
- **Dimension Tables**:
  - `DimCustomer` (`customer_sk` PK, `customer_id`, `full_name`, `email`, `city`, `region`, `loyalty_tier`, `effective_from`)
  - `DimProduct` (`product_sk` PK, `product_id`, `product_name`, `category`, `unit_price`)
  - `DimDate` (`date_key` PK as `YYYYMMDD`, `full_date`, `year`, `quarter`, `month`, `month_name`, `day_of_month`, `day_of_week`, `day_name`, `is_weekend`)

## Relationships

| From Table | From Column | To Table | To Column | Cardinality | Cross Filter |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `FactOrders` | `customer_sk` | `DimCustomer` | `customer_sk` | Many-to-One (`* : 1`) | Single |
| `FactOrders` | `product_sk` | `DimProduct` | `product_sk` | Many-to-One (`* : 1`) | Single |
| `FactOrders` | `date_key` | `DimDate` | `date_key` | Many-to-One (`* : 1`) | Single |

## Direct Lake & DP-600 Modeling Notes

- Surrogate keys (`customer_sk`, `product_sk`) and integer `date_key` keep relationships clean and avoid joining on natural keys or SCD Type 2 history rows.
- Mark `DimDate` as a date table in Power BI / Fabric semantic model using `full_date` once loaded.
- Keep `delivery_status` filtering explicit in DAX measures so delivered, shipped, and returned amounts remain transparent.
