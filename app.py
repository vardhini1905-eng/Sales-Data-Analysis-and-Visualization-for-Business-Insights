import streamlit as st
import pandas as pd

st.title("📊 Sales Data Analysis Dashboard")

# Load data
try:
    data = pd.read_excel("sales_data.xlsx")
except:
    st.error("❌ Excel file not found")
    st.stop()

# Clean columns
data.columns = data.columns.astype(str).str.strip().str.lower()

# Show columns
st.write("Columns in your file:", list(data.columns))

# Check if data exists
if data.shape[1] < 2:
    st.error("❌ Your Excel file has very few columns or is empty")
    st.stop()

# ------------------ SAFE COLUMN DETECTION ------------------

def find_column(keyword):
    for col in data.columns:
        if keyword in col:
            return col
    return None

order_col = find_column("order")
date_col = find_column("date")
product_col = find_column("product")
category_col = find_column("category")
region_col = find_column("region")
sales_col = find_column("sale")

# ------------------ CHECK IMPORTANT COLUMN ------------------

if sales_col is None:
    st.error("❌ Sales column not found → please check Excel file")
    st.stop()

# ------------------ KPIs ------------------

st.subheader("🔢 Key Performance Indicators")

col1, col2, col3 = st.columns(3)

col1.metric("Total Sales", int(data[sales_col].sum()))

if order_col:
    col2.metric("Total Orders", int(data[order_col].count()))
else:
    col2.metric("Total Orders", len(data))

col3.metric("Average Sales", int(data[sales_col].mean()))

# ------------------ FILTERS ------------------

st.sidebar.header("🔍 Filters")

if category_col:
    category = st.sidebar.multiselect(
        "Select Category",
        data[category_col].dropna().unique(),
        default=data[category_col].dropna().unique()
    )
else:
    category = []

if region_col:
    region = st.sidebar.multiselect(
        "Select Region",
        data[region_col].dropna().unique(),
        default=data[region_col].dropna().unique()
    )
else:
    region = []

filtered = data.copy()

if category_col:
    filtered = filtered[filtered[category_col].isin(category)]

if region_col:
    filtered = filtered[filtered[region_col].isin(region)]

# ------------------ CHARTS ------------------

if category_col:
    st.subheader("📊 Sales by Category")
    st.bar_chart(filtered.groupby(category_col)[sales_col].sum())

if region_col:
    st.subheader("📊 Sales by Region")
    st.bar_chart(filtered.groupby(region_col)[sales_col].sum())

# ------------------ MONTHLY TREND ------------------

if date_col:
    filtered[date_col] = pd.to_datetime(filtered[date_col], errors="coerce")
    filtered["month"] = filtered[date_col].dt.month

    st.subheader("📈 Monthly Sales Trend")
    st.line_chart(filtered.groupby("month")[sales_col].sum())
else:
    st.warning("⚠️ No Date column → skipping trend")

# ------------------ TOP PRODUCTS ------------------

if product_col:
    st.subheader("🏆 Top Products")
    top_products = (
        filtered.groupby(product_col)[sales_col]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )
    st.bar_chart(top_products)

st.success("✅ Dashboard running successfully")