import os
from extract import extract_sales_data, extract_products_api
from transform import (
    create_dim_customer,
    create_dim_product,
    create_dim_date,
    create_fact_sales
)
from load import load_to_bigquery


# Paths and Configuration
CSV_PATH = '../data/retail_sales.csv'
KEY_PATH = '../config/bigquery_key.json'
PROJECT_ID = 'retail-data-hub-488104' 
DATASET_ID = 'retail_hub'


# Extract

sales_df = extract_sales_data(CSV_PATH)
products_df = extract_products_api()

# Transform

dim_customer = create_dim_customer(sales_df)
dim_product = create_dim_product(products_df)
dim_date = create_dim_date(sales_df)

fact_sales = create_fact_sales(
    sales_df,
    dim_customer,
    dim_date,
    dim_product
)

# Load to BigQuery

load_to_bigquery(
    dim_customer,
    f'{PROJECT_ID}.{DATASET_ID}.dim_customer',
    PROJECT_ID,
    KEY_PATH
)

load_to_bigquery(
    dim_product,
    f'{PROJECT_ID}.{DATASET_ID}.dim_product',
    PROJECT_ID,
    KEY_PATH
)

load_to_bigquery(
    dim_date,
    f'{PROJECT_ID}.{DATASET_ID}.dim_date',
    PROJECT_ID,
    KEY_PATH
)

load_to_bigquery(
    fact_sales,
    f'{PROJECT_ID}.{DATASET_ID}.fact_sales',
    PROJECT_ID,
    KEY_PATH
)