import os
import numpy as np
import pandas as pd

np.random.seed(42)

RAW_PRICES_PATH = "data/raw/prices.csv"
OUT_DIR = "data/cleaned"
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------
# 1. BUILD Dim_AI_Model FROM REAL GITHUB PRICING DATASET
# ---------------------------------------------------------
raw_prices = pd.read_csv(RAW_PRICES_PATH)

# Filter to active, USD, token-priced models with valid input/output rates
valid = raw_prices[
    (raw_prices["status"].str.lower() == "active")
    & (raw_prices["currency"].str.upper() == "USD")
    & (raw_prices["input"].notna())
    & (raw_prices["output"].notna())
    & (raw_prices["output"] > 0)
].copy()

target_providers = ["openai", "anthropic", "google-gemini", "deepseek"]
selected_rows = []

for prov in target_providers:
    sub = valid[valid["provider_id"] == prov].sort_values("output")
    if len(sub) >= 2:
        # Pick 1 Economy (lowest output price) and 1 Flagship (highest output price)
        econ = sub.iloc[0].copy()
        econ["Model_Tier"] = "Economy"
        flag = sub.iloc[-1].copy()
        flag["Model_Tier"] = "Flagship"
        selected_rows.extend([econ, flag])

dim_ai_model = pd.DataFrame(selected_rows)[
    [
        "provider_id",
        "model_id",
        "display_name",
        "Model_Tier",
        "input",
        "output",
        "cached_input",
        "last_verified_at",
    ]
].reset_index(drop=True)

dim_ai_model.insert(0, "Model_Key", range(1, len(dim_ai_model) + 1))
dim_ai_model.rename(
    columns={
        "provider_id": "Provider",
        "model_id": "Model_ID",
        "display_name": "Model_Name",
        "input": "Input_Cost_Per_1M",
        "output": "Output_Cost_Per_1M",
        "cached_input": "Cached_Input_Per_1M",
        "last_verified_at": "Price_Verified_Date",
    },
    inplace=True,
)
dim_ai_model.to_csv(f"{OUT_DIR}/Dim_AI_Model.csv", index=False)

# ---------------------------------------------------------
# 2. BUILD Dim_Date (2025-01-01 to 2026-11-30)
# ---------------------------------------------------------
dates = pd.date_range("2025-01-01", "2026-11-30", freq="D")
dim_date = pd.DataFrame({"Date": dates})
dim_date["Year"] = dim_date["Date"].dt.year
dim_date["Quarter"] = "Q" + dim_date["Date"].dt.quarter.astype(str)
dim_date["Month_Num"] = dim_date["Date"].dt.month
dim_date["Month_Name"] = dim_date["Date"].dt.strftime("%b")
dim_date["Year_Month"] = dim_date["Date"].dt.strftime("%Y-%m")
dim_date["Day_Of_Week"] = dim_date["Date"].dt.day_name()
dim_date["Is_Weekend"] = dim_date["Date"].dt.day_of_week >= 5
dim_date.to_csv(f"{OUT_DIR}/Dim_Date.csv", index=False)

# ---------------------------------------------------------
# 3. BUILD Dim_Customer (80 B2B SaaS Accounts)
# ---------------------------------------------------------
tiers = ["Starter"] * 40 + ["Pro"] * 28 + ["Enterprise"] * 12
mrr_map = {"Starter": 499, "Pro": 2499, "Enterprise": 9500}
industries = ["FinTech", "HealthTech", "E-Commerce", "SaaS", "Logistics", "EdTech"]
regions = ["North America", "Europe", "APAC", "India"]

dim_customer = pd.DataFrame(
    {
        "Customer_ID": [f"CUST-{i:03d}" for i in range(1, 81)],
        "Company_Name": [f"Account_{i:03d}" for i in range(1, 81)],
        "Tier": tiers,
        "Monthly_Subscription_Fee": [mrr_map[t] for t in tiers],
        "Industry": np.random.choice(industries, 80),
        "Region": np.random.choice(regions, 80, p=[0.4, 0.25, 0.15, 0.2]),
        # Leak #4: Mark 6 Starter/Pro accounts as heavy "Power Users"
        "Usage_Profile": [
            "Power_User" if i in [3, 7, 14, 42, 48, 55] else "Standard"
            for i in range(1, 81)
        ],
    }
)
dim_customer.to_csv(f"{OUT_DIR}/Dim_Customer.csv", index=False)

# ---------------------------------------------------------
# 4. BUILD Dim_Cloud_Service (FOCUS-Aligned Cloud Services)
# ---------------------------------------------------------
services_spec = [
    ("EC2", "Compute", "Prod", "Core-Eng"),
    ("EC2", "Compute", "Staging", "Core-Eng"),
    ("EC2", "Compute", "Dev", "AI-Research"),
    ("EC2", "Compute", "Dev", "Untagged"),       # Leak #2: Shadow Spend
    ("RDS", "Database", "Prod", "Data-Platform"),
    ("RDS", "Database", "Staging", "Data-Platform"),
    ("RDS", "Database", "Dev", "Untagged"),      # Leak #2: Shadow Spend
    ("EKS", "Containers", "Prod", "Core-Eng"),
    ("EKS", "Containers", "Dev", "AI-Research"),
    ("S3", "Storage", "Prod", "Data-Platform"),
    ("Lambda", "Serverless", "Prod", "Core-Eng"),
    ("Lambda", "Serverless", "Dev", "Untagged"), # Leak #2: Shadow Spend
]
dim_cloud_service = pd.DataFrame(
    services_spec,
    columns=["Service_Name", "Service_Category", "Environment", "Owner_Team"],
)
dim_cloud_service.insert(0, "Service_ID", [f"SRV-{i:02d}" for i in range(1, len(dim_cloud_service) + 1)])
dim_cloud_service["Provider"] = "AWS"
dim_cloud_service["Tag_Compliance_Status"] = np.where(
    dim_cloud_service["Owner_Team"] == "Untagged", "Non-Compliant", "Compliant"
)
dim_cloud_service.to_csv(f"{OUT_DIR}/Dim_Cloud_Service.csv", index=False)

# ---------------------------------------------------------
# 5. BUILD Fact_Cloud_Billing (Daily Cloud Telemetry)
# ---------------------------------------------------------
cloud_rows = []
base_daily_cost = {
    "EC2": 220, "RDS": 160, "EKS": 280, "S3": 55, "Lambda": 40
}

for d in dates:
    growth_factor = 1 + 0.0008 * (d - dates[0]).days  # Steady SaaS growth
    is_wknd = d.day_of_week >= 5
    for _, srv in dim_cloud_service.iterrows():
        env_mult = 1.6 if srv["Environment"] == "Prod" else 0.7
        cost = base_daily_cost[srv["Service_Name"]] * env_mult * growth_factor * np.random.uniform(0.9, 1.15)
        compute_hrs = 24.0 if srv["Service_Category"] != "Serverless" else np.random.uniform(6, 18)

        # Leak #1: Idle Dev/Staging compute (<5% CPU on weekends & ~25% of weekdays)
        if srv["Environment"] in ["Dev", "Staging"] and srv["Service_Category"] in ["Compute", "Database", "Containers"]:
            if is_wknd or np.random.rand() < 0.25:
                cpu_util = np.random.uniform(0.5, 4.5)
            else:
                cpu_util = np.random.uniform(18, 55)
        else:
            cpu_util = np.random.uniform(42, 82)

        is_idle = 1 if (cpu_util < 5.0 and srv["Service_Category"] != "Storage") else 0

        cloud_rows.append(
            {
                "Date": d.strftime("%Y-%m-%d"),
                "Service_ID": srv["Service_ID"],
                "Compute_Hours": round(compute_hrs, 2),
                "Avg_CPU_Utilization_Pct": round(cpu_util, 2),
                "Billed_Cost_USD": round(cost, 2),
                "Is_Idle_Flag": is_idle,
            }
        )

fact_cloud = pd.DataFrame(cloud_rows)
fact_cloud.to_csv(f"{OUT_DIR}/Fact_Cloud_Billing.csv", index=False)

# ---------------------------------------------------------
# 6. BUILD Fact_AI_API_Usage (Daily LLM Token Logs)
# ---------------------------------------------------------
features = [
    ("Chat_Support", "Simple"),
    ("Data_Extraction", "Simple"),
    ("Doc_Summary", "Complex"),
    ("Code_Assist", "Complex"),
]

flagship_models = dim_ai_model[dim_ai_model["Model_Tier"] == "Flagship"]
economy_models = dim_ai_model[dim_ai_model["Model_Tier"] == "Economy"]

ai_rows = []
# Sample monthly-active usage per customer across dates to keep file ~120K rows (fast in Power BI)
for d in dates:
    growth_factor = 1 + 0.0012 * (d - dates[0]).days
    # Pick 45 active customers per day (weighted toward Enterprise & Power Users)
    active_custs = dim_customer.sample(n=45, replace=False)

    for _, cust in active_custs.iterrows():
        feat_name, complexity = features[np.random.randint(0, len(features))]

        # Leak #3: 65% of Simple tasks are mistakenly routed to Flagship models!
        if complexity == "Simple":
            use_flagship = np.random.rand() < 0.65
        else:
            use_flagship = np.random.rand() < 0.85

        model_pool = flagship_models if use_flagship else economy_models
        model = model_pool.sample(1).iloc[0]

        tier_mult = {"Starter": 1.0, "Pro": 2.8, "Enterprise": 7.5}[cust["Tier"]]
        power_mult = 9.0 if cust["Usage_Profile"] == "Power_User" else 1.0

        api_calls = int(np.random.uniform(120, 450) * tier_mult * power_mult * growth_factor)
        input_tokens = int(api_calls * np.random.uniform(450, 1200))
        output_tokens = int(api_calls * np.random.uniform(150, 450))

        api_cost = (input_tokens / 1_000_000) * model["Input_Cost_Per_1M"] + (
            output_tokens / 1_000_000
        ) * model["Output_Cost_Per_1M"]

        ai_rows.append(
            {
                "Date": d.strftime("%Y-%m-%d"),
                "Customer_ID": cust["Customer_ID"],
                "Model_Key": int(model["Model_Key"]),
                "Feature_Name": feat_name,
                "Task_Complexity": complexity,
                "API_Calls": api_calls,
                "Input_Tokens": input_tokens,
                "Output_Tokens": output_tokens,
                "API_Cost_USD": round(api_cost, 4),
            }
        )

fact_ai = pd.DataFrame(ai_rows)
fact_ai.to_csv(f"{OUT_DIR}/Fact_AI_API_Usage.csv", index=False)

# ---------------------------------------------------------
# QUICK AUDIT SUMMARY
# ---------------------------------------------------------
print("Generation complete! Files saved to data/cleaned/")
print(f"Dim_AI_Model: {len(dim_ai_model)} real models loaded")
print(dim_ai_model[["Model_Key", "Provider", "Model_Name", "Model_Tier", "Input_Cost_Per_1M", "Output_Cost_Per_1M"]])
print(f"\nFact_Cloud_Billing: {len(fact_cloud):,} rows | Total Cloud Spend: ${fact_cloud['Billed_Cost_USD'].sum():,.2f}")
print(f"Idle Cloud Waste: ${fact_cloud[fact_cloud['Is_Idle_Flag'] == 1]['Billed_Cost_USD'].sum():,.2f}")
print(f"Fact_AI_API_Usage: {len(fact_ai):,} rows | Total AI Spend: ${fact_ai['API_Cost_USD'].sum():,.2f}")