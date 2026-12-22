from getpass import getpass

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

password = getpass("MySQL password: ")
url = URL.create("mysql+pymysql", username="root", password=password,
                 host="localhost", database="ecommerce_analytics")
engine = create_engine(url)

# files for power bi
for table in ["customers", "orders", "rfm", "sales"]:
    df = pd.read_sql(f"SELECT * FROM {table}", engine)
    df.to_csv(f"data/clean/{table}.csv", index=False)
    print(table, len(df))