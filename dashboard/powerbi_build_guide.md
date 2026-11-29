
# Power BI Dashboard Build Guide

## Model
- Import `orders.csv`, `customers.csv`, `products.csv`.
- Relationships: Customers[customer_id] 1:* Orders[customer_id]; Products[product_id] 1:* Orders[product_id].
- Create a Calendar table and relate Calendar[Date] 1:* Orders[order_date].
- Mark Calendar as date table.

## Core DAX measures
```DAX
Net Revenue = CALCULATE(SUM(Orders[revenue]), Orders[order_status] = "Delivered")
Net Profit = CALCULATE(SUM(Orders[profit]), Orders[order_status] = "Delivered")
Delivered Orders = CALCULATE(DISTINCTCOUNT(Orders[order_id]), Orders[order_status] = "Delivered")
Active Customers = CALCULATE(DISTINCTCOUNT(Orders[customer_id]), Orders[order_status] = "Delivered")
AOV = DIVIDE([Net Revenue], [Delivered Orders])
Profit Margin % = DIVIDE([Net Profit], [Net Revenue])
Units Sold = CALCULATE(SUM(Orders[quantity]), Orders[order_status] = "Delivered")
Return + Cancelled Orders = CALCULATE(DISTINCTCOUNT(Orders[order_id]), Orders[order_status] IN {"Returned","Cancelled"})
```

## One-page executive layout
1. KPI cards: Net Revenue, Net Profit, Profit Margin %, Delivered Orders, Active Customers, AOV.
2. Line chart: Net Revenue by Month.
3. Clustered bar: Net Revenue and Net Profit by Category.
4. Donut: Revenue by Sales Channel.
5. Bar chart: Top 10 Products by Net Revenue.
6. Matrix: State > City with Revenue, Profit, Margin.
7. Slicers: Date, State, Category, Sales Channel, Customer Segment.

## Important business rule
Cancelled and Returned lines have zero realized revenue in this dataset. Use Delivered for sales/profit KPIs. Use all statuses only for issue-rate analysis.
