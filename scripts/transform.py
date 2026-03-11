from datetime import datetime
import hashlib
import pandas as pd

def hash_row(row):
    return hashlib.md5(str(row).encode()).hexdigest()

def create_dim_customer(sales_df):
    customers = sales_df[['Customer ID', 'Gender', 'Age']].drop_duplicates()
    customers['customer_sk'] = range(1, len(customers) + 1)  # Surrogate key
    customers['effective_from'] = datetime.now().date()
    customers['effective_to'] = None
    customers['is_current'] = True
    customers['hash'] = customers.apply(lambda row: hash_row(row[['Gender', 'Age']]), axis=1)
    return customers[['customer_sk', 'Customer ID', 'Gender', 'Age', 'effective_from', 'effective_to', 'is_current']]

def create_dim_product(products_df):
    products_df = products_df.rename(columns={'id': 'product_id', 'category': 'product_category'})
    products_df['product_sk'] = range(1, len(products_df) + 1)
    products_df['effective_from'] = datetime.now().date()
    products_df['effective_to'] = None
    products_df['is_current'] = True
    products_df['hash'] = products_df.apply(lambda row: hash_row(row[['title', 'price', 'description', 'product_category']]), axis=1)
    return products_df[['product_sk', 'product_id', 'title', 'price', 'description', 'product_category', 'effective_from', 'effective_to', 'is_current']]

def create_dim_date(sales_df):
    dates = pd.DataFrame({'date': pd.date_range(sales_df['Date'].min(), sales_df['Date'].max())})
    dates['date_sk'] = range(1, len(dates) + 1)
    dates['year'] = dates['date'].dt.year
    dates['month'] = dates['date'].dt.month
    dates['day'] = dates['date'].dt.day
    return dates

def create_fact_sales(sales_df, customers, dates, products_df):
    fact_sales = sales_df.merge(customers[['Customer ID', 'customer_sk']], on='Customer ID')
    fact_sales = fact_sales.merge(dates[['date', 'date_sk']], left_on='Date', right_on='date')
    fact_sales = fact_sales.merge(products_df[['product_category']].drop_duplicates(), left_on='Product Category', right_on='product_category', how='left')
    fact_sales['transaction_sk'] = range(1, len(fact_sales) + 1)
    return fact_sales[['transaction_sk', 'Transaction ID', 'date_sk', 'customer_sk', 'Product Category', 'Quantity', 'Price per Unit', 'Total Amount']]


