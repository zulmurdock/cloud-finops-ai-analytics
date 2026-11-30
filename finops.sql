CREATE DATABASE IF NOT EXISTS finops_db;
USE finops_db;

CREATE TABLE IF NOT EXISTS dim_date (
    Date DATE PRIMARY KEY,
    Year INT,
    Quarter VARCHAR(10),
    Month_Num INT,
    Month_Name VARCHAR(15),
    `Year_Month` VARCHAR(10),
    Day_Of_Week VARCHAR(15),
    Is_Weekend BOOLEAN
);

CREATE TABLE IF NOT EXISTS dim_customer (
    Customer_ID VARCHAR(20) PRIMARY KEY,
    Company_Name VARCHAR(50),
    Tier VARCHAR(20),
    Monthly_Subscription_Fee DECIMAL(10, 2),
    Industry VARCHAR(30),
    Region VARCHAR(30),
    Usage_Profile VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS dim_cloud_service (
    Service_ID VARCHAR(20) PRIMARY KEY,
    Service_Name VARCHAR(30),
    Service_Category VARCHAR(30),
    Environment VARCHAR(20),
    Owner_Team VARCHAR(30),
    Provider VARCHAR(20),
    Tag_Compliance_Status VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS dim_ai_model (
    Model_Key INT PRIMARY KEY,
    Provider VARCHAR(30),
    Model_ID VARCHAR(80),
    Model_Name VARCHAR(100),
    Model_Tier VARCHAR(20),
    Input_Cost_Per_1M DECIMAL(12, 6),
    Output_Cost_Per_1M DECIMAL(12, 6),
    Cached_Input_Per_1M DECIMAL(12, 6),
    Price_Verified_Date DATE
);

CREATE TABLE IF NOT EXISTS fact_cloud_billing (
    Billing_ID INT AUTO_INCREMENT PRIMARY KEY,
    Date DATE,
    Service_ID VARCHAR(20),
    Compute_Hours DECIMAL(8, 2),
    Avg_CPU_Utilization_Pct DECIMAL(6, 2),
    Billed_Cost_USD DECIMAL(12, 2),
    Is_Idle_Flag TINYINT,
    FOREIGN KEY (Date) REFERENCES dim_date(Date),
    FOREIGN KEY (Service_ID) REFERENCES dim_cloud_service(Service_ID)
);

CREATE TABLE IF NOT EXISTS fact_ai_api_usage (
    Usage_ID INT AUTO_INCREMENT PRIMARY KEY,
    Date DATE,
    Customer_ID VARCHAR(20),
    Model_Key INT,
    Feature_Name VARCHAR(40),
    Task_Complexity VARCHAR(20),
    API_Calls INT,
    Input_Tokens BIGINT,
    Output_Tokens BIGINT,
    API_Cost_USD DECIMAL(12, 4),
    FOREIGN KEY (Date) REFERENCES dim_date(Date),
    FOREIGN KEY (Customer_ID) REFERENCES dim_customer(Customer_ID),
    FOREIGN KEY (Model_Key) REFERENCES dim_ai_model(Model_Key)
);


SELECT 'fact_cloud_billing' AS table_name, COUNT(*) AS row_count, ROUND(SUM(Billed_Cost_USD), 2) AS total_usd
FROM fact_cloud_billing
UNION ALL
SELECT 'fact_ai_api_usage', COUNT(*), ROUND(SUM(API_Cost_USD), 2)
FROM fact_ai_api_usage;


SELECT
    s.Environment,
    s.Service_Name,
    s.Owner_Team,
    ROUND(SUM(f.Billed_Cost_USD), 2) AS total_spend,
    ROUND(SUM(CASE WHEN f.Is_Idle_Flag = 1 THEN f.Billed_Cost_USD ELSE 0 END), 2) AS idle_waste
FROM fact_cloud_billing f
JOIN dim_cloud_service s ON f.Service_ID = s.Service_ID
GROUP BY s.Environment, s.Service_Name, s.Owner_Team
HAVING idle_waste > 0
ORDER BY idle_waste DESC;


SELECT
    u.Feature_Name,
    u.Task_Complexity,
    m.Model_Tier,
    COUNT(*) AS log_entries,
    SUM(u.API_Calls) AS total_calls,
    ROUND(SUM(u.API_Cost_USD), 2) AS total_ai_cost
FROM fact_ai_api_usage u
JOIN dim_ai_model m ON u.Model_Key = m.Model_Key
GROUP BY u.Feature_Name, u.Task_Complexity, m.Model_Tier
ORDER BY total_ai_cost DESC;


SELECT
    c.Customer_ID,
    c.Tier,
    c.Usage_Profile,
    ROUND(c.Monthly_Subscription_Fee * 23, 2) AS est_23m_mrr,
    ROUND(COALESCE(SUM(u.API_Cost_USD), 0), 2) AS total_ai_cost,
    ROUND((c.Monthly_Subscription_Fee * 23) - COALESCE(SUM(u.API_Cost_USD), 0), 2) AS net_after_ai
FROM dim_customer c
LEFT JOIN fact_ai_api_usage u ON c.Customer_ID = u.Customer_ID
GROUP BY c.Customer_ID, c.Tier, c.Usage_Profile, c.Monthly_Subscription_Fee
ORDER BY net_after_ai ASC
LIMIT 10;