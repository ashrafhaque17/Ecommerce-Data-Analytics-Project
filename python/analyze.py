import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
orders = pd.read_csv(ROOT / "data" / "orders.csv", parse_dates=["order_date"])
# Remove exact duplicate rows safely
orders = orders.drop_duplicates().copy()

print("Rows after duplicate removal:", len(orders))
print("Remaining duplicates:", orders.duplicated().sum())
customers = pd.read_csv(ROOT / "data" / "customers.csv")
products = pd.read_csv(ROOT / "data" / "products.csv")

# Check customer ID matching
missing_customers = set(orders["customer_id"]) - set(customers["customer_id"])

# Check product ID matching
missing_products = set(orders["product_id"]) - set(products["product_id"])

print("\n========== ID VALIDATION ==========")
print("Unmatched customer IDs:", len(missing_customers))
print("Unmatched product IDs:", len(missing_products))

print("==================================\n")

# ==========================================
# DATA QUALITY & VALIDATION CHECKS
# ==========================================

print("\n========== DATA QUALITY REPORT ==========")

# 1. Dataset overview
print("\nTotal rows:", len(orders))
print("Total columns:", len(orders.columns))
print("Unique orders:", orders["order_id"].nunique())
print("Unique customers:", orders["customer_id"].nunique())

# 2. Duplicate records
print("\nExact duplicate rows:", orders.duplicated().sum())
# Inspect exact duplicate records
duplicates = orders[orders.duplicated(keep=False)]

print("\nDuplicate records preview:")
print(duplicates.sort_values("order_id").to_string(index=False))
# 3. Missing values
print("\nMissing values:")
print(orders.isnull().sum())

# 4. Invalid numeric values
numeric_columns = [
    "quantity", "unit_price", "discount_pct",
    "revenue", "cost", "profit"
]

print("\nInvalid numeric values:")
for col in numeric_columns:
    orders[col] = pd.to_numeric(orders[col], errors="coerce")
    print(f"{col}: {orders[col].isnull().sum()}")

# 5. Invalid business values
print("\nInvalid quantity:", (orders["quantity"] <= 0).sum())
print("Negative unit price:", (orders["unit_price"] < 0).sum())
print("Invalid discount:", (
    (orders["discount_pct"] < 0) |
    (orders["discount_pct"] > 1)
).sum())

# 6. Order status distribution
print("\nOrder status distribution:")
print(orders["order_status"].value_counts(dropna=False))

print("\n========== VALIDATION COMPLETE ==========\n")

# Business analysis: realized performance uses Delivered orders only
delivered = orders.loc[orders.order_status.eq("Delivered")].copy()
kpis = {
    "orders": delivered.order_id.nunique(),
    "customers": delivered.customer_id.nunique(),
    "revenue": delivered.revenue.sum(),
    "profit": delivered.profit.sum(),
    "aov": delivered.groupby("order_id").revenue.sum().mean()
}
print("\nKPI summary:", kpis)

# ==========================================
# MONTHLY & CATEGORY PERFORMANCE ANALYSIS
# ==========================================

# 1. Monthly Revenue and Profit
monthly = (
    delivered.assign(
        month=delivered["order_date"].dt.to_period("M").astype(str)
    )
    .groupby("month", as_index=False)
    .agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum")
    )
    .sort_values("month")
)

# 2. Monthly Revenue Growth Percentage
monthly["revenue_growth_pct"] = (
    monthly["revenue"].pct_change() * 100
).round(2)

# 3. Category Performance
category = (
    delivered.groupby("category", as_index=False)
    .agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum"),
        units=("quantity", "sum")
    )
    .sort_values("revenue", ascending=False)
)

# 4. Category Profit Margin
category["profit_margin_pct"] = (
    category["profit"] / category["revenue"] * 100
).round(2)

print("\nMonthly Performance:")
print(monthly.to_string(index=False))

print("\nCategory Performance:")
print(category.to_string(index=False))
# ==========================================
# CUSTOMER SEGMENTATION ANALYSIS
# ==========================================

# Customer-level purchase analysis
customer = delivered.groupby("customer_id").agg(
    orders=("order_id", "nunique"),
    revenue=("revenue", "sum"),
    profit=("profit", "sum")
).reset_index()

# One-time vs Repeat customers
customer["customer_type"] = customer["orders"].map(
    lambda x: "One-time" if x == 1 else "Repeat"
)

# Connect customer details
customer = customer.merge(
    customers[["customer_id", "city", "state", "age_group", "customer_segment"]],
    on="customer_id",
    how="left"
)

# Repeat customer summary
repeat_summary = customer.groupby("customer_type").agg(
    customers=("customer_id", "nunique"),
    total_revenue=("revenue", "sum"),
    avg_revenue=("revenue", "mean")
).reset_index()

# Customer segment performance
segment_summary = customer.groupby("customer_segment").agg(
    customers=("customer_id", "nunique"),
    total_orders=("orders", "sum"),
    revenue=("revenue", "sum"),
    profit=("profit", "sum")
).reset_index().sort_values("revenue", ascending=False)

# City-wise customer performance
city_summary = customer.groupby("city").agg(
    customers=("customer_id", "nunique"),
    revenue=("revenue", "sum"),
    profit=("profit", "sum")
).reset_index().sort_values("revenue", ascending=False)

print("\nRepeat Customer Analysis:")
print(repeat_summary.to_string(index=False))

print("\nCustomer Segment Performance:")
print(segment_summary.to_string(index=False))

print("\nTop 10 Cities by Revenue:")
print(city_summary.head(10).to_string(index=False))
# Product Performance Report Data
product_summary = delivered.groupby(
    ["product_id", "product_name", "category"],
    as_index=False
).agg(
    units_sold=("quantity", "sum"),
    revenue=("revenue", "sum"),
    profit=("profit", "sum"),
    total_cost=("cost", "sum")
)

product_summary["profit_margin_pct"] = (
    product_summary["profit"] /
    product_summary["revenue"] * 100
).round(2)

top_revenue_products = product_summary.sort_values(
    "revenue", ascending=False
).head(10)

top_profit_products = product_summary.sort_values(
    "profit", ascending=False
).head(10)

top_selling_products = product_summary.sort_values(
    "units_sold", ascending=False
).head(10)
out = ROOT / "outputs"
out.mkdir(exist_ok=True)
monthly.to_csv(out / "monthly_trend.csv", index=False)
category.to_csv(out / "category_performance.csv", index=False)
repeat_summary.to_csv(out / "repeat_customer_summary.csv", index=False)

# Customer analysis reports
customer.to_csv(out / "customer_analysis.csv", index=False)
segment_summary.to_csv(out / "customer_segment_summary.csv", index=False)
city_summary.to_csv(out / "city_performance.csv", index=False)
# Product performance reports
product_summary.to_csv(out / "product_performance.csv", index=False)
top_revenue_products.to_csv(out / "top_revenue_products.csv", index=False)
top_profit_products.to_csv(out / "top_profit_products.csv", index=False)
top_selling_products.to_csv(out / "top_selling_products.csv", index=False)
print("\nAll analysis reports saved successfully!")
fig, ax = plt.subplots(figsize=(11,5))
ax.plot(monthly.month, monthly.revenue, marker="o", linewidth=2)
ax.set_title("Monthly Delivered Revenue")
ax.set_ylabel("Revenue (INR)")
ax.tick_params(axis="x", rotation=60)
ax.grid(alpha=.25)
fig.tight_layout()
fig.savefig(out / "monthly_revenue.png", dpi=160)
print("\nOutputs saved to:", out)