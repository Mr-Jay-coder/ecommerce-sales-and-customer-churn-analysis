import pandas as pd
import numpy as np
from pathlib import Path

data_dir = Path(__file__).resolve().parent / 'DATA'

# 1. Raw Dataset Load Cheyadam
df = pd.read_csv(data_dir / 'raw_ecommerce_data.csv')
print("Initial Row Count:", len(df))
print("\nMissing Values Before Cleaning:\n", df.isnull().sum())

# 2. Duplicate Rows Remove Cheyadam (Oke Order_ID rendu sarlu undakudadhu)
df = df.drop_duplicates(subset=['Order_ID'], keep='first')

# 3. Text Formatting Fix Cheyadam ('hyderabad ' -> 'Hyderabad')
df['City'] = df['City'].str.strip().str.title()

# 4. Missing Values Handle Cheyadam
# City missing unte 'Unknown' ani pedatham
df['City'] = df['City'].fillna('Unknown')

# Unit_Price missing unte, aa Category yokka Median price tho fill chestham
df['Unit_Price'] = df.groupby('Category')['Unit_Price'].transform(lambda x: x.fillna(x.median()))

# Customer_Rating missing unte 0 (Not Rated) ani pedatham
df['Customer_Rating'] = df['Customer_Rating'].fillna(0)

# 5. Date Format Proper ga Marchadam
df['Order_Date'] = pd.to_datetime(df['Order_Date'])
df['Order_Month'] = df['Order_Date'].dt.to_period('M').astype(str)

# 6. Feature Engineering (Kotha Business Columns Create Cheyadam)
df['Gross_Amount'] = np.round(df['Quantity'] * df['Unit_Price'], 2)
df['Discount_Amount'] = np.round(df['Gross_Amount'] * (df['Discount_Percent'] / 100), 2)
df['Net_Revenue'] = np.round(df['Gross_Amount'] - df['Discount_Amount'], 2)
df['Delivery_Status'] = np.where(df['Delivery_Days'] > 5, 'Delayed', 'On-Time')

# 7. Clean Ayina Data ni Save Cheyadam
df.to_csv(data_dir / 'cleaned_ecommerce_data.csv', index=False)

print("\n--- CLEANING COMPLETE ---")
print("Final Clean Row Count:", len(df))
print("\nMissing Values After Cleaning:\n", df.isnull().sum())