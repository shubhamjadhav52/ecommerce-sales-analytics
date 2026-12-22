from getpass import getpass
from pathlib import Path

import pandas as pd
import pymysql
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

password = getpass("MySQL password: ")

conn = pymysql.connect(host="localhost", user="root", password=password)
with conn.cursor() as cur:
    cur.execute("CREATE DATABASE IF NOT EXISTS ecommerce_analytics")
conn.close()

url = URL.create("mysql+pymysql", username="root", password=password,
                 host="localhost", database="ecommerce_analytics")
engine = create_engine(url)

# one table per csv file
for file in Path("data/raw").glob("*.csv"):
    df = pd.read_csv(file)
    df.to_sql(file.stem, engine, if_exists="replace", index=False,
              chunksize=5000)
    print(file.stem, len(df))