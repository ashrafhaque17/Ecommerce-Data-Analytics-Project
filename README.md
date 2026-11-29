E-Commerce Sales & Customer Analytics

An end-to-end data analytics project that analyzes e-commerce sales, product performance, customer behavior, and business trends using Python, PostgreSQL, Pandas, and Streamlit.

Project Overview

This project analyzes e-commerce transaction data to generate meaningful business insights and support data-driven decision-making.

It includes data cleaning, exploratory data analysis, SQL-based analysis, and an interactive Streamlit dashboard.

Tools & Technologies

- Python – Data cleaning and analysis
- Pandas – Data manipulation and aggregation
- Matplotlib – Data visualization
- PostgreSQL – SQL queries and database analysis
- Streamlit – Interactive dashboard
- Git & GitHub – Version control and project sharing

Dataset

The project uses three datasets:

File| Description
"orders.csv"| Order transactions and sales details
"customers.csv"| Customer information
"products.csv"| Product information

The orders dataset contains information such as order date, product, quantity, revenue, cost, profit, sales channel, payment method, and order status.

Data Cleaning & Preparation

The project performs the following data quality checks:

- Removes exact duplicate records.
- Checks missing values.
- Validates numeric fields.
- Checks customer and product ID matching.
- Converts order dates into datetime format.
- Separates delivered orders for realized sales analysis.

Key Performance Indicators (KPIs)

- Total Orders
- Unique Customers
- Net Revenue
- Net Profit
- Profit Margin
- Repeat Customers

Cancelled and returned orders are excluded from realized sales calculations.

Analysis Performed

1. Sales Analysis

- Monthly revenue and profit trends
- Monthly growth analysis
- Sales channel performance
- Order status analysis

2. Product Analysis

- Top 10 products by revenue
- Top products by profit
- Best-selling products
- Category-wise performance

3. Customer Analysis

- Customer segmentation
- Repeat customer analysis
- City-wise customer performance
- Customer purchase behavior

4. Business Insights

- Revenue and profit performance
- Product and category contribution
- Customer behavior
- Business performance indicators

Interactive Streamlit Dashboard

The project includes six dashboard sections:

1. Overview
2. Sales Analysis
3. Product Analysis
4. Customer Analysis
5. Order Analysis
6. Business Insights

The dashboard also supports interactive filters and report downloads.

Project Structure

Ecommerce_Data_Analytics_Project/
│
├── data/
│   ├── orders.csv
│   ├── customers.csv
│   └── products.csv
│
├── dashboard/
│   └── dashboard.py
│
├── python/
│   └── analyze.py
│
├── sql/
│   └── analysis_queries.sql
│
├── outputs/
│   ├── monthly_trend.csv
│   ├── category_performance.csv
│   ├── customer_analysis.csv
│   ├── customer_segment_summary.csv
│   ├── repeat_customer_summary.csv
│   ├── city_performance.csv
│   ├── product_performance.csv
│   ├── top_revenue_products.csv
│   ├── top_profit_products.csv
│   ├── top_selling_products.csv
│   └── monthly_revenue.png
│
└── README.md

How to Run the Project

1. Clone the Repository

git clone YOUR_GITHUB_REPOSITORY_URL

2. Open the Project Folder

cd Ecommerce_Data_Analytics_Project

3. Install Required Libraries

pip install pandas matplotlib streamlit

Install any additional packages required by the dashboard if prompted.

4. Run Python Analysis

python python/analyze.py

This generates the analysis reports inside the "outputs" folder.

5. Launch the Streamlit Dashboard

streamlit run dashboard/dashboard.py

The dashboard will open in your browser.

PostgreSQL Analysis

The SQL analysis file is available at:

"sql/analysis_queries.sql"

Load the three CSV datasets into their corresponding PostgreSQL tables before executing the queries.

The SQL file includes queries for business KPIs, monthly sales, category performance, top products, repeat purchases, sales channels, and order status analysis.

Project Objective

The main objective of this project is to demonstrate practical data analytics skills by transforming raw e-commerce data into meaningful business insights through Python, SQL, and interactive visualizations.

---

Project Category: Data Analytics

Technologies: Python | PostgreSQL | Pandas | Streamlit | Matplotlib