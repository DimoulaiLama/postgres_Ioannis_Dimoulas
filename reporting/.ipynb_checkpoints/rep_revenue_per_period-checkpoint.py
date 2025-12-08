#!/usr/bin/env python
# coding: utf-8

# # Setup - Install Libraries

# In[2]:


# Run the following commands once, in order to install libraries - DO NOT Uncomment this line.

# Uncomment below lines

# !pip3 install --upgrade pip
# !pip install google-cloud-bigquery
# !pip install pandas-gbq -U
# !pip install db-dtypes
# !pip install packaging --upgrade


# # Import libraries

# In[3]:


# Import libraries
from google.cloud import bigquery
import pandas as pd
from pandas_gbq import to_gbq
import os

print('Libraries imported successfully')


# In[4]:


# Set the environment variable for Google Cloud credentials
# Place the path in which the .json file is located.

# Example (if .json is located in the same directory with the notebook)
# os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "at-arch-416714-6f9900ec7.json"

# -- YOUR CODE GOES BELOW THIS LINE
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "/Users/sarabhatt/Documents/Scripts/elegant-plating-476916-u9-8ca997af7423.json" # Edit path
# -- YOUR CODE GOES ABOVE THIS LINE


# In[5]:


# Set your Google Cloud project ID and BigQuery dataset details

# -- YOUR CODE GOES BELOW THIS

project_id = 'elegant-plating-476916-u9' # Edit with your project id
dataset_id = 'reporting_db' # Modify the necessary schema name: staging_db, reporting_db etc.
table_id = 'rep_revenue_per_period' # Modify the necessary table name: stg_customer, stg_city etc.

# -- YOUR CODE GOES ABOVE THIS LINE


# # SQL Query

# In[9]:


# Create a BigQuery client
client = bigquery.Client(project=project_id)

# -- YOUR CODE GOES BELOW THIS LINE

# Define your SQL query here
query = """

WITH revenue AS (
    SELECT
        payment_date,
        payment_amount AS amount,
        rental_id
    FROM
        `elegant-plating-476916-u9.staging_db.stg_payment`
),

filtered_revenue AS (
    SELECT
        r.payment_date,
        r.amount
    FROM
        revenue AS r
    INNER JOIN
        `elegant-plating-476916-u9.staging_db.stg_rental` AS t1
        ON r.rental_id = t1.rental_id
    INNER JOIN
        `elegant-plating-476916-u9.staging_db.stg_inventory` AS t2
        ON t1.inventory_id = t2.inventory_id
    INNER JOIN
        `elegant-plating-476916-u9.staging_db.stg_film` AS t3
        ON t2.film_id = t3.film_id
    WHERE
        t3.film_title <> 'GOODFELLAS SALUTE'
),

reporting_dates AS (
    SELECT
        reporting_period,
        reporting_date
    FROM
        `elegant-plating-476916-u9.reporting_db.reporting_periods_table`
    WHERE
        reporting_period IN ('Day', 'Month', 'Year')
),

revenue_per_period AS (
    SELECT
        'Day' AS reporting_period,
        date_trunc(filtered_revenue.payment_date, DAY) AS reporting_date,
        SUM(filtered_revenue.amount) AS total_revenue
    FROM
        filtered_revenue
    GROUP BY 1, 2

    UNION ALL

    SELECT
        'Month' AS reporting_period,
        date_trunc(filtered_revenue.payment_date, MONTH) AS reporting_date,
        SUM(filtered_revenue.amount) AS total_revenue
    FROM
        filtered_revenue
    GROUP BY 1, 2

    UNION ALL

    SELECT
        'Year' AS reporting_period,
        date_trunc(filtered_revenue.payment_date, YEAR) AS reporting_date,
        SUM(filtered_revenue.amount) AS total_revenue
    FROM
        filtered_revenue
    GROUP BY 1, 2
),

final AS (
    SELECT
        t1.reporting_period,
        t1.reporting_date,
        COALESCE(t2.total_revenue, 0) AS total_revenue
    FROM
        reporting_dates AS t1
    LEFT JOIN
        revenue_per_period AS t2
    ON
        t1.reporting_period = t2.reporting_period
        AND t1.reporting_date = t2.reporting_date
)

SELECT * FROM final
"""

# -- YOUR CODE GOES ABOVE THIS LINE

# Execute the query and store the result in a dataframe
df = client.query(query).to_dataframe()

# Explore some records
df.head()


# # Write to BigQuery

# In[10]:


# Define the full table ID
full_table_id = f"{project_id}.{dataset_id}.{table_id}"

# -- YOUR CODE GOES BELOW THIS LINE
# Define table schema based on the project description

schema = [
    bigquery.SchemaField('reporting_period', 'STRING'),
    bigquery.SchemaField('reporting_date', 'DATETIME'),
    bigquery.SchemaField('total_revenue', 'NUMERIC'),
    ]

# -- YOUR CODE GOES ABOVE THIS LINE


# In[11]:


# Create a BigQuery client
client = bigquery.Client(project=project_id)

# Check if the table exists
def table_exists(client, full_table_id):
    try:
        client.get_table(full_table_id)
        return True
    except Exception:
        return False

# Write the dataframe to the table (overwrite if it exists, create if it doesn't)
if table_exists(client, full_table_id):
    # If the table exists, overwrite it
    destination_table = f"{dataset_id}.{table_id}"
    # Write the dataframe to the table (overwrite if it exists)
    to_gbq(df, destination_table, project_id=project_id, if_exists='replace')
    print(f"Table {full_table_id} exists. Overwritten.")
else:
    # If the table does not exist, create it
    job_config = bigquery.LoadJobConfig(schema=schema)
    job = client.load_table_from_dataframe(df, full_table_id, job_config=job_config)
    job.result()  # Wait for the job to complete
    print(f"Table {full_table_id} did not exist. Created and data loaded.")


# In[12]:


# Below line converts your i.pynb file to .py python executable file. Modify the input and output names based
# on the table you are processing.
# Example:
# ! jupyter nbconvert stg_customer.ipynb --to python

# -- YOUR CODE GOES BELOW THIS LINE

get_ipython().system('python3 -m jupyter nbconvert rep_revenue_per_period.ipynb --to python')

# -- YOUR CODE GOES ABOVE THIS LINE


# In[32]:


get_ipython().system('python3 -m pip install nbconvert')


# In[1]:


get_ipython().system('python3 -m pip install nbconvert -U')


# In[ ]:




