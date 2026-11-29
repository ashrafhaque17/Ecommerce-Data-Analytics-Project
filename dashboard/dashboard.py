from pathlib import Path
from io import BytesIO

import pandas as pd
import streamlit as st
import plotly.express as px

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="E-Commerce Executive Dashboard",
    page_icon="📊",
    layout="wide"
)

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"


# ==========================================
# LOAD DATA
# ==========================================

@st.cache_data
def load_data():

    orders = pd.read_csv(DATA_DIR / "orders.csv")
    customers = pd.read_csv(DATA_DIR / "customers.csv")
    products = pd.read_csv(DATA_DIR / "products.csv")

    # Remove exact duplicate records
    orders = orders.drop_duplicates().copy()

    orders["order_date"] = pd.to_datetime(
        orders["order_date"], errors="coerce"
    )

    numeric_columns = [
        "quantity", "unit_price", "discount_pct",
        "revenue", "cost", "profit"
    ]

    for col in numeric_columns:
        if col in orders.columns:
            orders[col] = pd.to_numeric(
                orders[col], errors="coerce"
            )

    return orders, customers, products


try:
    df, customers, products = load_data()

except Exception as e:
    st.error(f"Data loading error: {e}")
    st.stop()


required_columns = [
    "order_date", "order_id", "customer_id",
    "product_id", "product_name", "category",
    "quantity", "revenue", "profit",
    "order_status", "sales_channel"
]

missing = [
    col for col in required_columns
    if col not in df.columns
]

if missing:
    st.error(f"Missing columns: {missing}")
    st.stop()


# ==========================================
# HEADER
# ==========================================

st.title("📊 E-Commerce Executive Dashboard")

st.caption(
    "Sales | Revenue | Profit | Product | Customer Analytics"
)

st.caption(
    "Data Analytics Project using Python, Pandas, "
    "Plotly and Streamlit"
)

# Dataset information
st.info(
    f"Dataset: {len(df):,} rows | "
    f"{df['order_id'].nunique():,} unique orders | "
    f"{df['customer_id'].nunique():,} customers"
)


# ==========================================
# ORDER STATUS OVERVIEW
# ==========================================

status_data = (
    df.groupby("order_status")
    .agg(
        Orders=("order_id", "nunique"),
        Revenue=("revenue", "sum")
    )
    .reset_index()
)

st.subheader("📦 Order Status Overview")

status_col1, status_col2 = st.columns(2)

with status_col1:
    fig_status = px.pie(
        status_data,
        names="order_status",
        values="Orders",
        hole=0.45,
        title="Order Status Distribution"
    )

    st.plotly_chart(
        fig_status,
        use_container_width=True
    )

with status_col2:
    st.dataframe(
        status_data,
        use_container_width=True,
        hide_index=True
    )

st.divider()


# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.title("⚙️ Dashboard Filters")

# Realized sales analysis uses Delivered orders only
delivered = df[
    df["order_status"] == "Delivered"
].copy()

if delivered.empty:
    st.error("No Delivered orders found.")
    st.stop()

categories = sorted(
    delivered["category"].dropna().unique().tolist()
)

channels = sorted(
    delivered["sales_channel"].dropna().unique().tolist()
)

product_names = sorted(
    delivered["product_name"].dropna().unique().tolist()
)

selected_categories = st.sidebar.multiselect(
    "Category",
    categories,
    default=categories
)

selected_channels = st.sidebar.multiselect(
    "Sales Channel",
    channels,
    default=channels
)

selected_products = st.sidebar.multiselect(
    "Product",
    product_names,
    default=product_names
)

if "payment_method" in delivered.columns:

    payments = sorted(
        delivered["payment_method"].dropna().unique().tolist()
    )

    selected_payments = st.sidebar.multiselect(
        "Payment Method",
        payments,
        default=payments
    )

else:
    selected_payments = None


valid_dates = delivered["order_date"].dropna()

if valid_dates.empty:
    st.error("No valid order dates found.")
    st.stop()

min_date = valid_dates.min().date()
max_date = valid_dates.max().date()

date_range = st.sidebar.date_input(
    "Order Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)


# ==========================================
# APPLY FILTERS
# ==========================================

filtered = delivered.copy()

filtered = filtered[
    filtered["category"].isin(selected_categories)
    & filtered["sales_channel"].isin(selected_channels)
    & filtered["product_name"].isin(selected_products)
]

if selected_payments is not None:
    filtered = filtered[
        filtered["payment_method"].isin(selected_payments)
    ]

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

    start_date, end_date = date_range

    filtered = filtered[
        filtered["order_date"].dt.date.between(
            start_date, end_date
        )
    ]

if filtered.empty:
    st.warning("No data available for selected filters.")
    st.stop()


# ==========================================
# KPI CALCULATIONS
# ==========================================

revenue = filtered["revenue"].sum()
profit = filtered["profit"].sum()

orders_count = filtered["order_id"].nunique()
customer_count = filtered["customer_id"].nunique()

profit_margin = (
    profit / revenue * 100 if revenue else 0
)

aov = (
    filtered.groupby("order_id")["revenue"].sum().mean()
)

customer_orders = (
    filtered.groupby("customer_id")["order_id"].nunique()
)

repeat_customers = int(
    (customer_orders > 1).sum()
)

repeat_rate = (
    repeat_customers / customer_count * 100
    if customer_count else 0
)


# ==========================================
# DASHBOARD SECTIONS
# ==========================================

overview_tab, sales_tab, product_tab, customer_tab, orders_tab, insights_tab = st.tabs(
    [
        "📊 Overview",
        "📈 Sales Analysis",
        "🏆 Product Analysis",
        "👥 Customer Analysis",
        "📦 Order Analysis",
        "💡 Business Insights"
    ]
)


# ==========================================
# 1. OVERVIEW
# ==========================================

with overview_tab:

    st.subheader("Business Performance")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Revenue", f"₹{revenue:,.0f}")
    c2.metric("Total Profit", f"₹{profit:,.0f}")
    c3.metric("Total Orders", f"{orders_count:,}")
    c4.metric("Total Customers", f"{customer_count:,}")

    c5, c6, c7 = st.columns(3)

    c5.metric("Profit Margin", f"{profit_margin:.2f}%")
    c6.metric("Average Order Value", f"₹{aov:,.0f}")
    c7.metric("Repeat Customer Rate", f"{repeat_rate:.2f}%")

    st.divider()

    monthly = (
        filtered.assign(
            month=filtered["order_date"]
            .dt.to_period("M").astype(str)
        )
        .groupby("month", as_index=False)
        .agg(
            Revenue=("revenue", "sum"),
            Profit=("profit", "sum")
        )
        .sort_values("month")
    )

    fig_overview = px.bar(
        monthly,
        x="month",
        y=["Revenue", "Profit"],
        barmode="group",
        title="Monthly Revenue vs Profit"
    )

    st.plotly_chart(
        fig_overview,
        use_container_width=True
    )


# ==========================================
# 2. SALES ANALYSIS
# ==========================================

with sales_tab:

    st.subheader("📈 Sales Performance Analysis")

    monthly = (
        filtered.assign(
            month=filtered["order_date"]
            .dt.to_period("M").astype(str)
        )
        .groupby("month", as_index=False)
        .agg(
            Revenue=("revenue", "sum"),
            Profit=("profit", "sum")
        )
        .sort_values("month")
    )

    monthly["Growth %"] = (
        monthly["Revenue"].pct_change() * 100
    ).round(2)

    left, right = st.columns(2)

    with left:

        fig_revenue = px.line(
            monthly,
            x="month",
            y="Revenue",
            markers=True,
            title="Monthly Revenue Trend"
        )

        st.plotly_chart(
            fig_revenue,
            use_container_width=True
        )

    with right:

        fig_growth = px.bar(
            monthly,
            x="month",
            y="Growth %",
            title="Month-over-Month Revenue Growth"
        )

        st.plotly_chart(
            fig_growth,
            use_container_width=True
        )

    st.subheader("Category Performance")

    category_data = (
        filtered.groupby("category", as_index=False)
        .agg(
            Revenue=("revenue", "sum"),
            Profit=("profit", "sum"),
            Units=("quantity", "sum")
        )
        .sort_values("Revenue", ascending=False)
    )

    category_data["Profit Margin %"] = (
        category_data["Profit"] /
        category_data["Revenue"] * 100
    ).round(2)

    fig_category = px.bar(
        category_data,
        x="category",
        y="Revenue",
        color="Profit",
        title="Revenue by Category"
    )

    st.plotly_chart(
        fig_category,
        use_container_width=True
    )

    st.dataframe(
        category_data,
        use_container_width=True,
        hide_index=True
    )

    channel_data = (
        filtered.groupby("sales_channel", as_index=False)
        ["revenue"].sum()
    )

    fig_channel = px.pie(
        channel_data,
        names="sales_channel",
        values="revenue",
        hole=0.45,
        title="Revenue by Sales Channel"
    )

    st.plotly_chart(
        fig_channel,
        use_container_width=True
    )


# ==========================================
# 3. PRODUCT ANALYSIS
# ==========================================

with product_tab:

    st.subheader("🏆 Product Performance")

    product_data = (
        filtered.groupby(
            ["product_id", "product_name", "category"],
            as_index=False
        )
        .agg(
            Units_Sold=("quantity", "sum"),
            Revenue=("revenue", "sum"),
            Profit=("profit", "sum")
        )
    )

    product_data["Profit Margin %"] = (
        product_data["Profit"] /
        product_data["Revenue"] * 100
    ).round(2)

    top_products = product_data.sort_values(
        "Revenue", ascending=False
    ).head(10)

    fig_products = px.bar(
        top_products,
        x="Revenue",
        y="product_name",
        orientation="h",
        title="Top 10 Products by Revenue"
    )

    fig_products.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(
        fig_products,
        use_container_width=True
    )

    st.subheader("Top Products by Profit")

    top_profit = product_data.sort_values(
        "Profit", ascending=False
    ).head(10)

    st.dataframe(
        top_profit,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Best-Selling Products")

    top_selling = product_data.sort_values(
        "Units_Sold", ascending=False
    ).head(10)

    st.dataframe(
        top_selling,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 4. CUSTOMER ANALYSIS
# ==========================================

with customer_tab:

    st.subheader("👥 Customer Performance")

    customer_data = (
        filtered.groupby("customer_id")
        .agg(
            Orders=("order_id", "nunique"),
            Revenue=("revenue", "sum"),
            Profit=("profit", "sum"),
            Last_Order=("order_date", "max")
        )
        .reset_index()
    )

    customer_data["Customer Type"] = customer_data[
        "Orders"
    ].apply(
        lambda x: "Repeat Customer"
        if x > 1 else "One-time Customer"
    )

    customer_data = customer_data.merge(
        customers[
            [
                "customer_id", "city", "state",
                "age_group", "customer_segment"
            ]
        ],
        on="customer_id",
        how="left"
    )

    customer_summary = (
        customer_data.groupby("Customer Type", as_index=False)
        .agg(
            Customers=("customer_id", "nunique"),
            Revenue=("Revenue", "sum")
        )
    )

    fig_customer = px.pie(
        customer_summary,
        names="Customer Type",
        values="Customers",
        hole=0.45,
        title="One-time vs Repeat Customers"
    )

    st.plotly_chart(
        fig_customer,
        use_container_width=True
    )

    st.subheader("Customer Segment Performance")

    segment_data = (
        customer_data.groupby("customer_segment", as_index=False)
        .agg(
            Customers=("customer_id", "nunique"),
            Orders=("Orders", "sum"),
            Revenue=("Revenue", "sum"),
            Profit=("Profit", "sum")
        )
        .sort_values("Revenue", ascending=False)
    )

    st.dataframe(
        segment_data,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Top 10 Cities by Revenue")

    city_data = (
        customer_data.groupby("city", as_index=False)
        .agg(
            Customers=("customer_id", "nunique"),
            Revenue=("Revenue", "sum"),
            Profit=("Profit", "sum")
        )
        .sort_values("Revenue", ascending=False)
        .head(10)
    )

    fig_city = px.bar(
        city_data,
        x="city",
        y="Revenue",
        title="Top 10 Cities by Revenue"
    )

    st.plotly_chart(
        fig_city,
        use_container_width=True
    )

    st.dataframe(
        city_data,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Customer RFM Overview")

    reference_date = filtered["order_date"].max()

    rfm = customer_data[
        ["customer_id", "Orders", "Revenue", "Last_Order"]
    ].copy()

    rfm["Recency (Days)"] = (
        reference_date - rfm["Last_Order"]
    ).dt.days

    rfm = rfm.rename(
        columns={
            "Orders": "Frequency",
            "Revenue": "Monetary"
        }
    )

    st.caption(
        "Recency = days since last purchase | "
        "Frequency = number of orders | "
        "Monetary = total revenue"
    )

    st.dataframe(
        rfm.sort_values("Monetary", ascending=False),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 5. ORDER ANALYSIS
# ==========================================

with orders_tab:

    st.subheader("📦 Order Status Analysis")

    st.caption(
        "Status overview uses the complete cleaned dataset. "
        "Sales KPIs above use Delivered orders only."
    )

    st.dataframe(
        status_data,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Delivered Order Details")

    display_columns = [
        "order_id", "order_date", "customer_id",
        "product_name", "category", "quantity",
        "revenue", "profit", "order_status"
    ]

    st.dataframe(
        filtered[display_columns],
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "📥 Download Delivered Orders CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="delivered_orders.csv",
        mime="text/csv"
    )


# ==========================================
# 6. BUSINESS INSIGHTS
# ==========================================

with insights_tab:

    st.subheader("💡 Business Insights")

    best_category = (
        filtered.groupby("category")["revenue"]
        .sum().idxmax()
    )

    best_product = (
        product_data.sort_values(
            "Revenue", ascending=False
        ).iloc[0]["product_name"]
    )

    best_city = (
        customer_data.groupby("city")["Revenue"]
        .sum().idxmax()
    )

    best_channel = (
        filtered.groupby("sales_channel")["revenue"]
        .sum().idxmax()
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Top Revenue Category", best_category)
        st.metric("Top Revenue Product", best_product)

    with col2:
        st.metric("Top Revenue City", best_city)
        st.metric("Top Sales Channel", best_channel)

    st.divider()

    st.markdown("### Key Business Observations")

    st.write(
        f"1. *{best_category}* is the leading category "
        "by revenue in the selected data."
    )

    st.write(
        f"2. *{best_product}* is the highest revenue "
        "product in the selected data."
    )

    st.write(
        f"3. *{best_city}* is the leading city "
        "by revenue in the selected data."
    )

    st.write(
        f"4. Repeat customer rate is {repeat_rate:.2f}%."
    )

    st.write(
        f"5. Overall profit margin is {profit_margin:.2f}%."
    )


# ==========================================
# CSV DOWNLOAD
# ==========================================

st.divider()

st.subheader("📥 Export Filtered Data")

st.download_button(
    "Download Filtered Sales CSV",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="ecommerce_filtered_sales.csv",
    mime="text/csv"
)


# ==========================================
# PDF BUSINESS REPORT
# ==========================================

def create_pdf():

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph(
            "E-Commerce Business Report",
            styles["Title"]
        )
    )

    elements.append(Spacer(1, 18))

    report_metrics = [
        f"Total Revenue: Rs. {revenue:,.2f}",
        f"Total Profit: Rs. {profit:,.2f}",
        f"Total Orders: {orders_count}",
        f"Total Customers: {customer_count}",
        f"Profit Margin: {profit_margin:.2f}%",
        f"Average Order Value: Rs. {aov:,.2f}",
        f"Repeat Customer Rate: {repeat_rate:.2f}%"
    ]

    for metric in report_metrics:
        elements.append(
            Paragraph(metric, styles["Normal"])
        )
        elements.append(Spacer(1, 6))

    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph("Top 10 Products", styles["Heading2"])
    )

    table_data = [
        ["Product", "Revenue", "Profit", "Units"]
    ]

    for _, row in top_products.iterrows():

        table_data.append([
            str(row["product_name"]),
            f"{row['Revenue']:,.2f}",
            f"{row['Profit']:,.2f}",
            str(row["Units_Sold"])
        ])

    table = Table(table_data, repeatRows=1)

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 7),
            ("FONTSIZE", (0, 0), (-1, -1), 8)
        ])
    )

    elements.append(table)

    doc.build(elements)

    buffer.seek(0)

    return buffer.getvalue()


st.subheader("📄 Export Business Report")

st.download_button(
    "Download PDF Report",
    data=create_pdf(),
    file_name="ecommerce_business_report.pdf",
    mime="application/pdf"
)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "E-Commerce Data Analytics Project | "
    "Python | Pandas | Plotly | Streamlit | PostgreSQL"
)