# E-commerce Sales and Customer Analytics

Analysis of two years (2024 to 2025) of e-commerce orders to understand sales, profit and customer behaviour. The data is synthetic and generated with Python.

**Tools:** Python (Pandas, NumPy, Matplotlib), MySQL, SQL, Power BI

## Data
20,000 customers, 500 products, 77,660 orders and 149,578 order lines.

## Steps
1. Generated the data (`scripts/01_generate_data.py`)
2. Loaded it into MySQL (`scripts/02_load_data.py`)
3. Checked duplicates, missing values and broken links, then added data types and keys (`sql/01_cleaning.sql`)
4. Analysed sales, profit, categories, products and repeat customers (`sql/02_analysis.sql`)
5. Segmented customers using RFM (`scripts/03_rfm.py`)
6. Exported the tables and built a two page Power BI dashboard (`scripts/04_export_csv.py`)

## Results (delivered orders)
- Net sales of INR 270.2 million and profit of INR 62.8 million (23.25% margin)
- Average order value of about INR 3,990
- Champions are about 17% of buying customers but bring about 55% of net sales
- Electronics leads in sales, while Fashion earns the most profit
- Maharashtra is the top state and Organic Search the top acquisition channel
- About 8% of all orders were returned

## Dashboard
![Sales Overview](screenshots/sales_overview.png)

![Customer Segments](screenshots/customer_segments.png)

## How to run
```
pip install -r requirements.txt
python scripts/01_generate_data.py
python scripts/02_load_data.py
```
Run `sql/01_cleaning.sql` and `sql/02_analysis.sql` in MySQL Workbench, then:
```
python scripts/03_rfm.py
python scripts/04_export_csv.py
```
