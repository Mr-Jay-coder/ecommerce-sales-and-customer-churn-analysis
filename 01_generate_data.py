import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from pathlib import Path

np.random.seed(42)
n_rows = 10000
data_dir = Path(__file__).resolve().parent / 'DATA'
data_dir.mkdir(exist_ok=True)

customer_ids = [f'CUST_{i:04d}' for i in range(1, 2501)]
categories = ['Electronics', 'Clothing', 'Home & Kitchen', 'Beauty', 'Books']
cities = ['Hyderabad', 'Bengaluru', 'Mumbai', 'Delhi', 'Chennai', 'Pune']
payment_modes = ['UPI', 'Credit Card', 'Debit Card', 'COD', 'Net Banking']

data = {
    'Order_ID': [f'ORD_{i:05d}' for i in range(1, n_rows + 1)],
    'Customer_ID': np.random.choice(customer_ids, n_rows),
    'Order_Date': [datetime(2025, 1, 1) + timedelta(days=random.randint(0, 364)) for _ in range(n_rows)],
    'Category': np.random.choice(categories, n_rows, p=[0.3, 0.25, 0.2, 0.15, 0.1]),
    'City': np.random.choice(cities, n_rows),
    'Payment_Mode': np.random.choice(payment_modes, n_rows),
    'Quantity': np.random.randint(1, 5, n_rows),
    'Unit_Price': np.round(np.random.uniform(200, 15000, n_rows), 2),
    'Discount_Percent': np.random.choice([0, 5, 10, 15, 20, 30], n_rows),
    'Delivery_Days': np.random.randint(1, 12, n_rows),
    'Customer_Rating': np.random.choice([1, 2, 3, 4, 5, np.nan], n_rows, p=[0.08, 0.07, 0.15, 0.35, 0.25, 0.10]),
    'Is_Returned': np.random.choice(['Yes', 'No'], n_rows, p=[0.12, 0.88])
}

df = pd.DataFrame(data)

# Real-world messy data add chesthunnam (duplicates, nulls, text issues)
df = pd.concat([df, df.sample(150, random_state=42)], ignore_index=True)
df.loc[df.sample(frac=0.03).index, 'City'] = np.nan
df.loc[df.sample(frac=0.02).index, 'Unit_Price'] = np.nan
df.loc[df.sample(frac=0.05).index, 'City'] = 'hyderabad '

df.to_csv(data_dir / 'raw_ecommerce_data.csv', index=False)
print("Success! Dataset created with rows:", len(df))