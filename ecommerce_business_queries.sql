-- 1. Monthly Revenue Trend

SELECT 
    Order_Month,
    COUNT(Order_ID) AS Total_Orders,
    ROUND(SUM(Net_Revenue), 2) AS Total_Revenue,
    ROUND(AVG(Net_Revenue), 2) AS Avg_Order_Value
FROM ecommerce_orders
GROUP BY Order_Month
ORDER BY Order_Month;

-- 2. Customer Churn Segmentation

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

-- 3. City-wise Delay & Return Impact

SELECT 
    City,
    COUNT(Order_ID) AS Total_Orders,
    SUM(CASE WHEN Delivery_Status = 'Delayed' THEN 1 ELSE 0 END) AS Delayed_Orders,
    ROUND(SUM(CASE WHEN Delivery_Status = 'Delayed' THEN 1.0 ELSE 0 END) * 100 / COUNT(*), 2) AS Delay_Percent,
    ROUND(SUM(CASE WHEN Is_Returned = 'Yes' THEN 1.0 ELSE 0 END) * 100 / COUNT(*), 2) AS Return_Percent
FROM ecommerce_orders
GROUP BY City
ORDER BY Delay_Percent DESC;

-- 4. Top 2 Categories per City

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

