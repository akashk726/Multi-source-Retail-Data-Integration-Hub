import pandas as pd
import requests

def extract_sales_data(csv_path):
    sales_df = pd.read_csv(csv_path)
    sales_df['Date'] = pd.to_datetime(sales_df['Date'])  # Convert to datetime
    sales_df['Product Category'] = sales_df['Product Category'].str.lower()  # Normalize
    return sales_df

def extract_products_api():
    response = requests.get('https://fakestoreapi.com/products')
    if response.status_code == 200:
        products = response.json()
        products_df = pd.DataFrame(products)
        products_df['category'] = products_df['category'].str.lower()  # Normalize
        return products_df
    else:
        raise Exception("API request failed")