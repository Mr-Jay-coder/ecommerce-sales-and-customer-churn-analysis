import pandas as pd
import sqlite3
from pathlib import Path

project_dir = Path(__file__).resolve().parent
data_dir = project_dir / 'DATA'

# 1. Cleaned Data load chesi SQLite Database lo table ga create cheyadam
df = pd.read_csv(data_dir / 'cleaned_ecommerce_data.csv')
conn = sqlite3.connect(data_dir / 'ecommerce_analytics.db')
df.to_sql('ecommerce_orders', conn, if_exists='replace', index=False)

print("SQL Database & Table 'ecommerce_orders' Ready!\n")

# --- QUERY 1: Monthly Revenue & Order Trend (Month-over-Month Growth) ---
query_1 = """
SELECT 
    Order_Month,
    COUNT(Order_ID) AS Total_Orders,
    ROUND(SUM(Net_Revenue), 2) AS Total_Revenue,
    ROUND(AVG(Net_Revenue), 2) AS Avg_Order_Value
FROM ecommerce_orders
GROUP BY Order_Month
ORDER BY Order_Month;
"""
print("--- 1. MONTHLY REVENUE TREND ---")
print(pd.read_sql(query_1, conn))

# --- QUERY 2: Customer Churn Segmentation (RFM Logic - Recency & Frequency) ---
# Business Logic: Dataset end date '2025-12-31' nunchi > 90 days order pettakapothe 'Churned'
query_2 = """
WITH Customer_Summary AS (
    SELECT 
        Customer_ID,
        COUNT(Order_ID) AS Total_Orders,
        ROUND(SUM(Net_Revenue), 2) AS Total_Spent,
        MAX(Order_Date) AS Last_Order_Date,
        CAST(julianday('2025-12-31') - julianday(MAX(Order_Date)) AS INT) AS Days_Since_Last_Order
    FROM ecommerce_orders
    GROUP BY Customer_ID
)
SELECT 
    CASE 
        WHEN Days_Since_Last_Order > 90 THEN 'Churned (>90 Days)'
        WHEN Days_Since_Last_Order BETWEEN 45 AND 90 THEN 'At Risk (45-90 Days)'
        ELSE 'Active (<45 Days)'
    END AS Customer_Status,
    COUNT(Customer_ID) AS Customer_Count,
    ROUND(AVG(Total_Orders), 1) AS Avg_Orders,
    ROUND(SUM(Total_Spent), 2) AS Segment_Revenue
FROM Customer_Summary
GROUP BY Customer_Status
ORDER BY Customer_Count DESC;
"""
print("\n--- 2. CUSTOMER CHURN SEGMENTATION ---")
print(pd.read_sql(query_2, conn))

# --- QUERY 3: City-wise Delivery Delay & Return Rate Impact ---
query_3 = """
SELECT 
    City,
    COUNT(Order_ID) AS Total_Orders,
    SUM(CASE WHEN Delivery_Status = 'Delayed' THEN 1 ELSE 0 END) AS Delayed_Orders,
    ROUND(SUM(CASE WHEN Delivery_Status = 'Delayed' THEN 1.0 ELSE 0 END) * 100 / COUNT(*), 2) AS Delay_Percent,
    ROUND(SUM(CASE WHEN Is_Returned = 'Yes' THEN 1.0 ELSE 0 END) * 100 / COUNT(*), 2) AS Return_Percent
FROM ecommerce_orders
GROUP BY City
ORDER BY Delay_Percent DESC;
"""
print("\n--- 3. CITY-WISE DELAY & RETURN ANALYSIS ---")
print(pd.read_sql(query_3, conn))

# --- QUERY 4: Top 2 Revenue Generating Categories in Each City (Window Function: RANK) ---
query_4 = """
WITH Category_City_Sales AS (
    SELECT 
        City,
        Category,
        ROUND(SUM(Net_Revenue), 2) AS Revenue,
        RANK() OVER (PARTITION BY City ORDER BY SUM(Net_Revenue) DESC) AS Sales_Rank
    FROM ecommerce_orders
    WHERE City != 'Unknown'
    GROUP BY City, Category
)
SELECT City, Category, Revenue, Sales_Rank
FROM Category_City_Sales
WHERE Sales_Rank <= 2;
"""
print("\n--- 4. TOP 2 CATEGORIES PER CITY (WINDOW FUNCTION) ---")
print(pd.read_sql(query_4, conn))

# Save SQL queries separately in a .sql file for GitHub portfolio!
with (project_dir / 'ecommerce_business_queries.sql').open('w') as f:
    f.write("-- 1. Monthly Revenue Trend\n" + query_1 + "\n")
    f.write("-- 2. Customer Churn Segmentation\n" + query_2 + "\n")
    f.write("-- 3. City-wise Delay & Return Impact\n" + query_3 + "\n")
    f.write("-- 4. Top 2 Categories per City\n" + query_4 + "\n")

conn.close()
print("\nSaved pure SQL file: 'ecommerce_business_queries.sql' for GitHub!")