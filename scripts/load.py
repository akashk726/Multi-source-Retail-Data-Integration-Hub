from google.cloud import bigquery
from google.oauth2 import service_account

def load_to_bigquery(df, table_id, project_id, key_path):
    credentials = service_account.Credentials.from_service_account_file(key_path)
    client = bigquery.Client(credentials=credentials, project=project_id)
    job_config = bigquery.LoadJobConfig(write_disposition='WRITE_TRUNCATE')  # Overwrite for simplicity
    job = client.load_table_from_dataframe(df, table_id, job_config=job_config)
    job.result()  # Wait for job to complete
    print(f"Loaded {len(df)} rows to {table_id}")

