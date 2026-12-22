from getpass import getpass

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

password = getpass("MySQL password: ")
url = URL.create("mysql+pymysql", username="root", password=password,
                 host="localhost", database="ecommerce_analytics")
engine = create_engine(url)

query = """
SELECT customer_id, MAX(order_date) AS last_order,
       COUNT(DISTINCT order_id) AS frequency, SUM(net_sales) AS monetary
FROM sales
GROUP BY customer_id
"""
rfm = pd.read_sql(query, engine)

rfm["last_order"] = pd.to_datetime(rfm["last_order"])
today = rfm["last_order"].max() + pd.Timedelta(days=1)
rfm["recency"] = (today - rfm["last_order"]).dt.days

# scores 1 to 5
rfm["r"] = pd.qcut(rfm["recency"].rank(method="first"), 5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm["f"] = pd.cut(rfm["frequency"], [0, 1, 2, 3, 5, np.inf], labels=[1, 2, 3, 4, 5]).astype(int)
rfm["m"] = pd.qcut(rfm["monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)

r, f = rfm["r"], rfm["f"]
conditions = [
    (r >= 4) & (f >= 4),
    (r >= 3) & (f >= 3),
    (r >= 4) & (f == 1),
    r >= 3,
    f >= 2,
]
names = ["Champions", "Loyal", "New", "Promising", "At Risk"]
rfm["segment"] = np.select(conditions, names, default="Lost")

summary = rfm.groupby("segment").agg(
    customers=("customer_id", "count"),
    avg_recency=("recency", "mean"),
    avg_orders=("frequency", "mean"),
    revenue=("monetary", "sum"),
).round(1).sort_values("revenue", ascending=False)
print(summary)

rfm.to_csv("data/clean/rfm.csv", index=False)
rfm.to_sql("rfm", engine, if_exists="replace", index=False)

summary["customers"].sort_values().plot(kind="barh", title="Customers by segment")
plt.tight_layout()
plt.savefig("screenshots/rfm_segments.png")
plt.show()