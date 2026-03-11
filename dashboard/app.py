import streamlit as st
from google.cloud import bigquery
from google.oauth2 import service_account
import pandas as pd
import plotly.express as px
from datetime import datetime

# ────────────────────────────────────────────────
# CONFIGURATION
# ────────────────────────────────────────────────
KEY_PATH = '../config/bigquery_key.json'
PROJECT_ID = 'retail-data-hub-488104'

credentials = service_account.Credentials.from_service_account_file(KEY_PATH)
client = bigquery.Client(credentials=credentials, project=PROJECT_ID)

@st.cache_data(ttl=300)
def run_query(query):
    return client.query(query).to_dataframe()

st.set_page_config(
    page_title="Retail Hub Monitoring Dashboard",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 Retail Data Integration Hub – Monitoring Dashboard")
st.markdown("Explore sales performance and product category insights from integrated Kaggle + Fake Store API data.")


# SIDEBAR FILTERS

with st.sidebar:
    st.header("Filters")

    with st.form("filters_form"):

        min_date = datetime(2020, 1, 1).date()
        max_date = datetime(2026, 12, 31).date()
        default_start = datetime(2022, 1, 1).date()
        default_end = datetime(2025, 12, 31).date()

        date_range = st.date_input(
            "Select date range",
            value=(default_start, default_end),
            min_value=min_date,
            max_value=max_date
        )

        selected_gender = st.radio(
            "Gender",
            options=["All", "Male", "Female"],
            horizontal=True
        )

        # Fetch categories safely
        cat_query = f"""
        SELECT DISTINCT product_category
        FROM `{PROJECT_ID}.retail_hub.product_category_analysis`
        ORDER BY product_category
        """
        category_options = run_query(cat_query)["product_category"].tolist()

        selected_categories = st.multiselect(
            "Product Categories",
            options=category_options
        )

        submitted = st.form_submit_button("Apply Filters")

# BUILD WHERE CLAUSES

sales_filters = []
category_filters = []

if len(date_range) == 2:
    start_date, end_date = date_range

    sales_filters.append(f"""
    CAST(CONCAT(CAST(year AS STRING), '-', 
    LPAD(CAST(month AS STRING), 2, '0'), '-01') AS DATE)
    BETWEEN '{start_date}' AND '{end_date}'
    """)

if selected_gender != "All":
    sales_filters.append(f"Gender = '{selected_gender}'")

if selected_categories:
    cats = ", ".join(f"'{c}'" for c in selected_categories)
    category_filters.append(f"product_category IN ({cats})")

sales_where = " AND ".join(sales_filters) if sales_filters else "TRUE"
category_where = " AND ".join(category_filters) if category_filters else "TRUE"

# KPI METRICS (NULL SAFE AT SQL LEVEL)

kpi_query = f"""
SELECT 
    IFNULL(SUM(total_sales), 0) AS total_sales,
    IFNULL(AVG(avg_sale), 0) AS overall_avg_sale,
    IFNULL(SUM(transaction_count), 0) AS total_transactions
FROM `{PROJECT_ID}.retail_hub.sales_performance`
WHERE {sales_where}
"""

kpi_df = run_query(kpi_query)

col1, col2, col3 = st.columns(3)

total_sales = kpi_df["total_sales"].iloc[0]
avg_sale = kpi_df["overall_avg_sale"].iloc[0]
total_txn = kpi_df["total_transactions"].iloc[0]

col1.metric("Total Sales", f"₹{total_sales:,.0f}")
col2.metric("Avg Transaction Value", f"₹{avg_sale:,.0f}")
col3.metric("Total Transactions", int(total_txn))

st.divider()


# TABS

tab1, tab2, tab3 = st.tabs(
    ["📈 Sales Performance", "🛍️ Product Categories", "📋 Raw Samples"]
)

# TAB 1 – SALES TREND

with tab1:
    st.subheader("Monthly Sales Trend")

    trend_query = f"""
    SELECT year, month, IFNULL(SUM(total_sales), 0) AS monthly_sales
    FROM `{PROJECT_ID}.retail_hub.sales_performance`
    WHERE {sales_where}
    GROUP BY year, month
    ORDER BY year, month
    """

    trend_df = run_query(trend_query)

    if not trend_df.empty:
        trend_df["period"] = (
            trend_df["year"].astype(str)
            + "-"
            + trend_df["month"].astype(str).str.zfill(2)
        )

        fig = px.line(
            trend_df,
            x="period",
            y="monthly_sales",
            markers=True,
            title="Sales Trend Over Time"
        )

        fig.update_layout(
            xaxis_title="Month-Year",
            yaxis_title="Sales (₹)"
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No sales data matches selected filters.")


# TAB 2 – CATEGORY ANALYSIS

with tab2:
    st.subheader("Category Breakdown")

    cat_query = f"""
    SELECT *
    FROM `{PROJECT_ID}.retail_hub.product_category_analysis`
    WHERE {category_where}
    ORDER BY total_sales DESC
    """

    cat_df = run_query(cat_query)

    if not cat_df.empty:

        col_left, col_right = st.columns(2)

        with col_left:
            fig_pie = px.pie(
                cat_df,
                values="total_sales",
                names="product_category",
                hole=0.4,
                title="Sales Distribution by Category"
            )
            st.plotly_chart(fig_pie, use_container_width=True)

        with col_right:
            fig_bar = px.bar(
                cat_df,
                x="product_category",
                y="total_sales",
                color="total_quantity",
                text_auto=True,
                title="Total Sales by Category"
            )
            st.plotly_chart(fig_bar, use_container_width=True)

        st.dataframe(
            cat_df.style.format({
                "total_sales": "₹{:,.0f}",
                "total_quantity": "{:,.0f}",
                "avg_product_price": "₹{:,.2f}"
            }),
            use_container_width=True
        )
    else:
        st.info("No category data available.")

# TAB 3 – RAW DATA

with tab3:
    st.subheader("Recent Sales Records")

    sample_sales_query = f"""
    SELECT *
    FROM `{PROJECT_ID}.retail_hub.sales_performance`
    WHERE {sales_where}
    LIMIT 100
    """

    st.dataframe(run_query(sample_sales_query), use_container_width=True)

    st.subheader("Category Snapshot")

    sample_cat_query = f"""
    SELECT *
    FROM `{PROJECT_ID}.retail_hub.product_category_analysis`
    LIMIT 20
    """

    st.dataframe(run_query(sample_cat_query), use_container_width=True)

# Footer
st.markdown("---")
st.caption(
    f"Data from BigQuery • Last refreshed: "
    f"{datetime.now().strftime('%Y-%m-%d %H:%M IST')} • Akash's Retail Hub"
)