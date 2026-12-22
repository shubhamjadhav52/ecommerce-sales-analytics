"""
Step 2 - Generate simulated e-commerce data for an Indian online store (2024-2025).
All data is simulated. Writes 4 CSV files to data/raw:
customers, products, orders, order_items
"""
import numpy as np
import pandas as pd
from pathlib import Path

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(42)

START, END = pd.Timestamp("2024-01-01"), pd.Timestamp("2025-12-31")
N_CUSTOMERS = 20000

# ------------------------------------------------------------------
# 2.1 Calendar: some days are busier (sales, festive season, weekends)
# ------------------------------------------------------------------
days = pd.date_range(START, END, freq="D")
n_days = len(days)
month, day = days.month.to_numpy(), days.day.to_numpy()

weight = np.ones(n_days)
weight[(month == 1) & (day >= 18) & (day <= 26)] *= 1.6      # Republic Day sale
weight[(month == 7) & (day <= 15)] *= 1.3                    # end of season sale
festive = ((month == 10) | ((month == 11) & (day <= 15)))
weight[festive] *= 1.9                                       # festive season (Diwali)
weight[(month == 11) & (day >= 24)] *= 1.5                   # Black Friday week
weight[(month == 12) & (day >= 20)] *= 1.3                   # year-end sale
weight[days.day_of_week.to_numpy() >= 5] *= 1.15             # weekends
weight *= 1 + 0.35 * np.arange(n_days) / n_days              # the store grows over time
is_sale_day = weight >= 1.45
cum = np.cumsum(weight)

def sample_days(low_idx, high_idx):
    """Pick a day index between low and high (inclusive), busier days are more likely."""
    u = rng.uniform(cum[low_idx] - weight[low_idx], cum[high_idx])
    return np.clip(np.searchsorted(cum, u), low_idx, high_idx)

# ------------------------------------------------------------------
# 2.2 Products
# ------------------------------------------------------------------
# category, subcategory, how many products, min price, max price, cost as share of price (min, max)
SUBCATS = [
    ("Electronics", "Smartphones", 18, 8000, 70000, .86, .93),
    ("Electronics", "Laptops", 10, 30000, 120000, .88, .94),
    ("Electronics", "Headphones", 20, 500, 12000, .62, .78),
    ("Electronics", "Smartwatches", 12, 1500, 25000, .70, .82),
    ("Electronics", "Accessories", 40, 150, 2500, .45, .65),
    ("Fashion", "Men's Clothing", 40, 400, 4000, .42, .58),
    ("Fashion", "Women's Clothing", 50, 400, 6000, .40, .58),
    ("Fashion", "Footwear", 20, 600, 7000, .48, .62),
    ("Fashion", "Fashion Accessories", 10, 200, 3000, .40, .55),
    ("Home & Kitchen", "Cookware", 25, 300, 5000, .60, .75),
    ("Home & Kitchen", "Furnishing", 25, 400, 9000, .58, .74),
    ("Home & Kitchen", "Appliances", 25, 1500, 20000, .72, .86),
    ("Beauty", "Skincare", 25, 150, 2500, .45, .62),
    ("Beauty", "Makeup", 20, 150, 3000, .42, .60),
    ("Beauty", "Haircare", 15, 150, 1800, .48, .64),
    ("Books", "Fiction", 15, 150, 700, .60, .74),
    ("Books", "Non-fiction", 15, 200, 900, .60, .74),
    ("Books", "Exam Prep", 10, 250, 1200, .62, .76),
    ("Sports", "Fitness Equipment", 20, 500, 15000, .62, .76),
    ("Sports", "Sportswear", 15, 400, 4000, .45, .60),
    ("Sports", "Outdoor", 10, 600, 8000, .60, .74),
    ("Grocery", "Packaged Food", 20, 60, 800, .78, .88),
    ("Grocery", "Beverages", 15, 50, 900, .78, .88),
    ("Toys", "Toys & Games", 15, 150, 3500, .52, .68),
    ("Toys", "Baby Products", 10, 200, 4000, .55, .70),
]
BRANDS = ["Zenith", "Nova", "Aero", "Kiva", "Urban", "Pure", "Vista", "Orion", "Bolt", "Luma",
          "Terra", "Pixel", "Mango", "Crest", "Alta", "Veda", "Spark", "Indus", "Aura", "Prime"]

rows = []
for category, sub, count, pmin, pmax, cmin, cmax in SUBCATS:
    for _ in range(count):
        price = np.exp(rng.uniform(np.log(pmin), np.log(pmax)))
        price = max(round(price / 10) * 10 - 1, 49)
        rows.append((category, sub, rng.choice(BRANDS), price, round(price * rng.uniform(cmin, cmax), 2)))
products = pd.DataFrame(rows, columns=["category", "subcategory", "brand", "list_price", "cost_price"])
products.insert(0, "product_id", [f"P{i:04d}" for i in range(1, len(products) + 1)])
products.insert(1, "product_name", [f"{b} {s} {i:03d}" for i, (b, s) in
                                    enumerate(zip(products["brand"], products["subcategory"]), 1)])
N_PRODUCTS = len(products)

# how popular each product is (a few bestsellers, a long tail)
SUBCAT_POPULARITY = {"Smartphones": 0.15, "Laptops": 0.07, "Appliances": 0.35, "Smartwatches": 0.5,
                     "Furnishing": 0.7, "Fitness Equipment": 0.6, "Accessories": 1.6}   # expensive items sell less often
popularity = rng.lognormal(0, 0.9, N_PRODUCTS) * products["subcategory"].map(SUBCAT_POPULARITY).fillna(1.0).to_numpy()
is_electronics = (products["category"] == "Electronics").to_numpy()
is_fashion = (products["category"] == "Fashion").to_numpy()
p_normal = popularity / popularity.sum()
festive_pop = popularity * np.where(is_electronics, 1.8, 1.0) * np.where(is_fashion, 1.3, 1.0)
p_festive = festive_pop / festive_pop.sum()

# ------------------------------------------------------------------
# 2.3 Customers
# ------------------------------------------------------------------
CITIES = [  # city, state, tier, share
    ("Mumbai", "Maharashtra", 1, 11), ("Delhi", "Delhi", 1, 11), ("Bengaluru", "Karnataka", 1, 9),
    ("Hyderabad", "Telangana", 1, 7), ("Chennai", "Tamil Nadu", 1, 6), ("Kolkata", "West Bengal", 1, 6),
    ("Pune", "Maharashtra", 1, 6), ("Ahmedabad", "Gujarat", 2, 5), ("Surat", "Gujarat", 2, 4),
    ("Jaipur", "Rajasthan", 2, 4), ("Lucknow", "Uttar Pradesh", 2, 4), ("Kochi", "Kerala", 2, 3),
    ("Chandigarh", "Chandigarh", 2, 3), ("Indore", "Madhya Pradesh", 2, 4), ("Nagpur", "Maharashtra", 2, 3),
    ("Patna", "Bihar", 3, 3), ("Bhopal", "Madhya Pradesh", 3, 3), ("Nashik", "Maharashtra", 3, 3),
    ("Guwahati", "Assam", 3, 2), ("Ranchi", "Jharkhand", 3, 2),
]
CHANNELS = ["Organic Search", "Paid Search", "Social Media", "Email", "Referral", "Direct"]
CHANNEL_SHARE = [.28, .22, .20, .08, .12, .10]
SEGMENTS = ["one_time", "occasional", "loyal", "vip"]          # hidden customer types
SEGMENT_SHARE = {                                              # by acquisition channel
    "Organic Search": [.42, .38, .15, .05], "Paid Search": [.47, .35, .14, .04],
    "Social Media": [.58, .30, .10, .02], "Email": [.34, .38, .22, .06],
    "Referral": [.30, .38, .24, .08], "Direct": [.38, .38, .19, .05]}
EXTRA_ORDERS_PER_MONTH = {"one_time": 0, "occasional": .30, "loyal": 1.1, "vip": 2.4}
LIFETIME_DAYS = {"one_time": 1, "occasional": 330, "loyal": 600, "vip": 1000}

city_idx = rng.choice(len(CITIES), N_CUSTOMERS, p=np.array([c[3] for c in CITIES]) / sum(c[3] for c in CITIES))
channel = rng.choice(CHANNELS, N_CUSTOMERS, p=CHANNEL_SHARE)
segment = np.empty(N_CUSTOMERS, dtype=object)
for ch in CHANNELS:
    m = channel == ch
    segment[m] = rng.choice(SEGMENTS, m.sum(), p=SEGMENT_SHARE[ch])

signup_idx = np.searchsorted(cum, rng.uniform(0, cum[-1], N_CUSTOMERS))
signup_idx = np.clip(signup_idx, 0, n_days - 1)
buys = rng.random(N_CUSTOMERS) < 0.97              # 3% register but never order

order_order = np.argsort(signup_idx, kind="stable")  # customer ids follow signup date
customers = pd.DataFrame({
    "customer_id": [f"C{i:05d}" for i in range(1, N_CUSTOMERS + 1)],
    "gender": rng.choice(["Female", "Male"], N_CUSTOMERS, p=[.47, .53])[order_order],
    "age": np.clip(rng.normal(31, 9, N_CUSTOMERS), 18, 65).round().astype(int)[order_order],
    "city": np.array([CITIES[i][0] for i in city_idx])[order_order],
    "state": np.array([CITIES[i][1] for i in city_idx])[order_order],
    "signup_date": days[signup_idx][order_order].strftime("%Y-%m-%d"),
    "acquisition_channel": channel[order_order],
})
signup_idx, segment, buys = signup_idx[order_order], segment[order_order], buys[order_order]
tier = np.array([CITIES[i][2] for i in city_idx])[order_order]

# ------------------------------------------------------------------
# 2.4 Orders: first order on the signup day, then repeat orders until the customer drifts away
# ------------------------------------------------------------------
lifetime = np.array([rng.exponential(LIFETIME_DAYS[s]) for s in segment]).astype(int)
last_idx = np.minimum(n_days - 1, signup_idx + lifetime)
months_active = np.maximum(last_idx - signup_idx, 0) / 30
rate = np.array([EXTRA_ORDERS_PER_MONTH[s] for s in segment])
n_extra = rng.poisson(rate * months_active)
n_extra[~buys] = 0
n_extra[last_idx <= signup_idx] = 0

first_cust = np.where(buys)[0]
extra_cust = np.repeat(np.arange(N_CUSTOMERS), n_extra)
order_cust = np.concatenate([first_cust, extra_cust])
order_day = np.concatenate([signup_idx[first_cust],
                            sample_days(signup_idx[extra_cust] + 1, last_idx[extra_cust])])
sort = np.lexsort((rng.random(len(order_day)), order_day))
order_cust, order_day = order_cust[sort], order_day[sort]
N_ORDERS = len(order_day)

orders = pd.DataFrame({
    "order_id": [f"O{i:06d}" for i in range(1, N_ORDERS + 1)],
    "customer_id": customers["customer_id"].to_numpy()[order_cust],
    "order_date": days[order_day].strftime("%Y-%m-%d"),
})

# ------------------------------------------------------------------
# 2.5 Order items
# ------------------------------------------------------------------
n_items = rng.choice([1, 2, 3, 4, 5], N_ORDERS, p=[.45, .30, .15, .07, .03])
item_order = np.repeat(np.arange(N_ORDERS), n_items)
N_ITEMS = len(item_order)
item_festive = festive[order_day][item_order]
item_product = np.where(item_festive,
                        rng.choice(N_PRODUCTS, N_ITEMS, p=p_festive),
                        rng.choice(N_PRODUCTS, N_ITEMS, p=p_normal))

grocery = (products["category"] == "Grocery").to_numpy()[item_product]
quantity = np.where(grocery, rng.choice([1, 2, 3, 4, 5], N_ITEMS, p=[.45, .25, .15, .10, .05]),
                    rng.choice([1, 2, 3], N_ITEMS, p=[.82, .14, .04]))

DISCOUNTS = [0, 5, 10, 15, 20, 25, 30, 40, 50]
P_NORMAL = [.30, .18, .20, .14, .10, .04, .025, .01, .005]
P_SALE = [.08, .08, .14, .18, .18, .14, .12, .05, .03]
item_sale = is_sale_day[order_day][item_order]
discount = np.where(item_sale, rng.choice(DISCOUNTS, N_ITEMS, p=P_SALE),
                    rng.choice(DISCOUNTS, N_ITEMS, p=P_NORMAL))

order_items = pd.DataFrame({
    "order_item_id": np.arange(1, N_ITEMS + 1),
    "order_id": orders["order_id"].to_numpy()[item_order],
    "product_id": products["product_id"].to_numpy()[item_product],
    "quantity": quantity,
    "unit_price": products["list_price"].to_numpy()[item_product],
    "discount_percent": discount,
})

# ------------------------------------------------------------------
# 2.6 Order details: payment, status, shipping, delivery time, rating
# ------------------------------------------------------------------
payment = rng.choice(["UPI", "Credit Card", "Debit Card", "COD", "Net Banking", "Wallet"], N_ORDERS,
                     p=[.42, .16, .14, .18, .05, .05])
net_value = pd.Series(quantity * order_items["unit_price"].to_numpy() * (1 - discount / 100)).groupby(item_order).sum().to_numpy()
has_fashion = pd.Series(is_fashion[item_product]).groupby(item_order).max().to_numpy()

p_cancel = 0.04 + 0.05 * (payment == "COD")
p_return = 0.04 + 0.08 * has_fashion
u = rng.random(N_ORDERS)
status = np.where(u < p_cancel, "Cancelled", np.where(u < p_cancel + p_return, "Returned", "Delivered"))

order_tier = tier[order_cust]
delivery_days = rng.integers(2, 6, N_ORDERS) + (order_tier - 1) + (rng.random(N_ORDERS) < 0.12) * rng.integers(1, 4, N_ORDERS)
delivery_days = np.where(status == "Cancelled", np.nan, delivery_days)

rating = np.full(N_ORDERS, np.nan)
rated = (status != "Cancelled") & (rng.random(N_ORDERS) < 0.55)
for label, mask, probs in [("on time", rated & (status == "Delivered") & (delivery_days < 7), [.04, .06, .14, .34, .42]),
                           ("late", rated & (status == "Delivered") & (delivery_days >= 7), [.12, .14, .24, .30, .20]),
                           ("returned", rated & (status == "Returned"), [.30, .25, .20, .15, .10])]:
    rating[mask] = rng.choice([1, 2, 3, 4, 5], mask.sum(), p=probs)

orders["order_status"] = status
orders["payment_method"] = payment
orders["shipping_fee"] = np.where(net_value >= 499, 0, 40)
orders["delivery_days"] = delivery_days
orders["rating"] = rating

# ------------------------------------------------------------------
# 2.7 Save and summarise
# ------------------------------------------------------------------
customers.to_csv(RAW_DIR / "customers.csv", index=False)
products.to_csv(RAW_DIR / "products.csv", index=False)
orders.to_csv(RAW_DIR / "orders.csv", index=False)
order_items.to_csv(RAW_DIR / "order_items.csv", index=False)

delivered = orders["order_status"] == "Delivered"
per_customer = orders.groupby("customer_id").size()
print(f"customers  {len(customers):>9,}   (placed at least one order: {len(per_customer):,})")
print(f"products   {len(products):>9,}")
print(f"orders     {len(orders):>9,}   {orders['order_date'].min()} to {orders['order_date'].max()}")
print(f"order lines{len(order_items):>9,}")
print("\nOrder status share (%):")
print((orders["order_status"].value_counts(normalize=True) * 100).round(1).to_string())
print(f"\nCustomers with 2 or more orders: {(per_customer >= 2).mean() * 100:.1f}%")
print(f"Net sales of delivered orders: INR {net_value[delivered.to_numpy()].sum() / 1e6:,.1f} million")
print(f"Average order value: INR {net_value.mean():,.0f}")