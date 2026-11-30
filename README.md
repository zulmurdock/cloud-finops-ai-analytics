# PulseAI FinOps & AI Cost Optimization Suite

An end-to-end **Cloud FinOps & AI API Unit Economics Analytics Platform** engineered to diagnose gross margin compression, isolate idle multi-cloud infrastructure waste, and model dynamic LLM routing savings for a B2B AI SaaS company (**PulseAI**).

Built with **Python (`pandas`, `SQLAlchemy`, `PyMySQL`)**, a normalized **MySQL Star Schema**, and a 3-page **Microsoft Power BI** executive dashboard featuring a custom dark-slate theme, reconciled DAX measures, and an interactive **What-If Model Routing Simulator**.

---

## Business Problem & Executive Context

Between **January 2025 and November 2026**, PulseAI maintained steady recurring revenue (**$4.69M Total Subscription MRR**, `~$203.9K/mo`), yet monthly gross margins eroded steadily from **~53% down to ~18%** (averaging **36.83%** across the 23-month window).

Leadership lacked unified visibility across two disconnected cost centers:
1. **Multi-Cloud Infrastructure (`$1.94M`):** Over-provisioned `Dev` and `Staging` compute/database resources running at low CPU utilization (`~20%`) alongside unallocated shadow infrastructure lacking FinOps ownership tags.
2. **Generative AI API Token Spend (`$1.02M`):** Unchecked routing of simple, low-complexity tasks (`Doc_Summary`, `Code_Assist`, `Chat_Support`, `Data_Extraction`) to expensive `Flagship` LLM tiers, pushing high-volume `Power_User` accounts into negative gross margins.

---

## Key Audited Metrics & Financial Impact

All KPIs reconcile directly between MySQL validation queries and the Power BI semantic model across **$2.96M** in combined infrastructure and AI expenditure:

| Financial / Operational KPI | Audited Baseline | Key Diagnostic Finding |
| :--- | :---: | :--- |
| **Total Infra & AI Spend** | **$2.96M** | `$1.94M` Cloud Infrastructure (`65.5%`) + `$1.02M` AI API Spend (`34.5%`) |
| **Total Subscription MRR** | **$4.69M** | Fixed recurring revenue compressed by rising monthly AI token costs |
| **Baseline Gross Margin %** | **36.83%** | Compressed from `~53%` (Jan 2025) to `~18%` (Oct 2026) |
| **Idle Cloud Waste** | **$374.89K** (`19.33%`) | Concentrated in `EC2` (`$0.19M`), `RDS` (`$0.10M`), and `EKS` (`$0.08M`) |
| **Untagged Shadow Spend** | **$269.49K** (`86.11%` compliant) | Unassigned `Dev` workloads (`EC2` `$141K`, `RDS` `$103K`, `Lambda` `$26K`) |
| **Simple Task Flagship Spend** | **$447.86K** (`43.7%` of AI) | Low-complexity tasks over-routed to high-cost `Flagship` models |
| **Simulated Routing Savings** | **$220.65K** *(at `50%` shift)* | Lifts overall company Gross Margin by **+470 bps** (`36.83%` → `41.53%`) |

---

## Architecture & Data Engineering Pipeline

```text
Raw Cloud Billing & AI Usage Logs (CSV)
                 │
                 ▼
┌─────────────────────────────────────────┐
│   Python ETL (etl/load_finops_to_sql.py)│
│  • Schema validation & null handling    │
│  • Date key & surrogate key mapping     │
│  • Batch ingestion via SQLAlchemy       │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│     MySQL Data Warehouse (Star Schema)  │
│  • Dimensions: dim_date, dim_customer,  │
│    dim_cloud_service, dim_ai_model      │
│  • Facts: fact_cloud_billing,           │
│    fact_ai_api_usage                    │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│   Power BI Semantic Layer & Dashboard   │
│  • Custom Dark-Slate Theme (#0F172A)    │
│  • Reconciled DAX KPIs & What-If Slider │
│  • 3 Executive Pages & Audit Matrices   │
└─────────────────────────────────────────┘
```

### Star Schema Data Model (`MySQL`)
* **`dim_date`:** Calendar grain (`Date`, `Year_Month`, `Quarter`, `Year`) supporting chronological time-intelligence and monthly MRR reconciliation.
* **`dim_customer`:** Account metadata (`Customer_ID`, `Subscription_Tier` [`Starter`, `Pro`, `Enterprise`], `Usage_Profile` [`Standard`, `Power_User`], `Monthly_Subscription_Fee`).
* **`dim_cloud_service`:** Infrastructure catalog (`Service_ID`, `Provider`, `Service_Name` [`EC2`, `RDS`, `EKS`, `Lambda`, `S3`], `Environment` [`Prod`, `Staging`, `Dev`], `Owner_Team`, `Tag_Status`).
* **`dim_ai_model`:** LLM catalog (`Model_ID`, `Model_Name`, `Model_Tier` [`Flagship`, `Economy`], `Cost_Per_1K_Tokens`).
* **`fact_cloud_billing`:** Resource-level daily/monthly cloud spend, idle waste dollars, and CPU utilization metrics (`$1,939,568.52` reconciled).
* **`fact_ai_api_usage`:** Granular API call logs by customer, feature, task complexity (`Simple` vs. `Complex`), token volume, and spend (`$1,023,605.18` reconciled).

---

## Dashboard Walkthrough (3-Page Power BI Suite)

### Page 1: PulseAI FinOps Executive Overview
Provides C-suite and VP Engineering leadership with a unified view of infrastructure spend, AI token spend, recurring revenue, and margin trajectory.
* **Margin Compression Combo Chart:** Plots monthly combined spend against `Gross Margin %`, visually exposing how rising AI usage erodes profitability even when MRR remains constant.
* **AI Spend by Customer Tier:** Breaks down token consumption across `Pro` (`$0.5M`), `Enterprise` (`$0.3M`), and `Starter` (`$0.2M`) tiers.
* **Cloud vs. AI Spend Trajectory:** Stacked monthly comparison tracking AI's growing share of total COGS.
* **Untagged Shadow Spend by Service:** Highlights `$269.49K` in unallocated `Dev` spend across `EC2` (`$141K`), `RDS` (`$103K`), and `Lambda` (`$26K`).

![Executive Overview](assets/01_executive_overview.png)

---

### Page 2: PulseAI Cloud Waste & Governance
Drills into the **$1.94M** cloud infrastructure footprint to pinpoint underutilized compute and enforce FinOps tagging policies.
* **Idle Waste vs. Active Spend by Service:** Separates idle capacity (`$0.19M` on `EC2`, `$0.10M` on `RDS`, `$0.08M` on `EKS`) from productive workloads.
* **Cloud Spend vs. CPU Utilization Scatter:** Clusters `Dev` and `Staging` workloads at **~20% average CPU utilization** versus `Prod` workloads at **~62%**, identifying immediate rightsizing and auto-shutdown candidates.
* **Cloud Spend by Owner Team & Tag Compliance:** Contrasts tagged spend across `Core-Eng` (`$931K`), `Data-Platform` (`$418K`), and `AI-Research` (`$321K`) against `$269K` in `Untagged` non-compliant spend.
* **Resource-Level FinOps Audit Matrix:** Sortable audit table listing exact service, environment, owner team, tag compliance status, total spend, idle waste dollars, and idle percentage (`19.33%` overall).

![Cloud Waste & Governance](assets/02_cloud_waste_governance.png)

---

### Page 3: PulseAI Unit Economics & Model Routing
Connects LLM token economics directly to customer-level profitability and enables interactive cost-reduction modeling.
* **What-If Model Routing Simulator (`Simple-to-Economy Shift %`):** Dynamic parameter slider (`0%` to `100%`) calculating real-time cost savings when shifting `Simple` tasks off `Flagship` models onto `Economy` models—showing **$220.65K in savings** and a **41.53% simulated gross margin** at a `50%` shift.
* **AI Spend by Feature & Model Tier:** Reveals that `Doc_Summary`, `Code_Assist`, `Chat_Support`, and `Data_Extraction` run almost exclusively on `Flagship` models despite high volumes of simple requests.
* **Baseline vs. Simulated Monthly AI Spend:** Compares historical monthly AI spend against simulated post-routing spend across all 23 months.
* **Subscription MRR vs. AI Cost by Usage Profile & Customer Audit Matrix:** Exposes negative-margin `Power_User` accounts (e.g., `Account_055` at `-$33,845.68` net margin, `Account_042` at `-$27,423.84`) alongside per-account routing savings potential.

![AI Unit Economics & Simulation](assets/03_ai_unit_economics_simulation.png)

---

## Core DAX Measures & Simulation Logic

```dax
// Combined Infrastructure & AI Cost of Goods Sold
Total Infra & AI Spend = [Total Cloud Spend] + [Total AI Spend]

// Baseline Gross Margin %
Gross Margin % =
DIVIDE (
    [Total Subscription MRR] - [Total Infra & AI Spend],
    [Total Subscription MRR],
    0
)

// Flagship LLM Spend Eligible for Economy Routing
Simple Task Flagship Spend =
CALCULATE (
    [Total AI Spend],
    fact_ai_api_usage[Task_Complexity] = "Simple",
    Dim_ai_model[Model_Tier] = "Flagship"
)

// Dynamic What-If Routing Savings (Assuming ~98.7% Unit Cost Reduction on Economy Tier)
Dynamic Routing Savings $ =
[Simple Task Flagship Spend]
    * 'Simple-to-Economy Shift %'[Simple-to-Economy Shift % Value]
    * [Economy Cost Reduction Factor]

// Simulated Gross Margin % Post-Routing
Simulated Gross Margin % =
VAR SimulatedSpend = [Total Infra & AI Spend] - [Dynamic Routing Savings $]
RETURN
DIVIDE (
    [Total Subscription MRR] - SimulatedSpend,
    [Total Subscription MRR],
    0
)
```

---

## Actionable FinOps & Engineering Recommendations

1. **Implement Dynamic LLM Intent Routing (`$220.65K – $441.30K` Annualized Savings):** Deploy a lightweight classifier before inference to route `Simple` requests in `Doc_Summary` and `Data_Extraction` to `Economy` models, recovering **+470 bps** in gross margin at just a `50%` shift.
2. **Enforce Automated Off-Hours Scheduling for `Dev` & `Staging` (`$374.89K` Waste Pool):** Target `EC2`, `RDS`, and `EKS` instances averaging `~20%` CPU utilization with automated non-business-hour shutdown policies and instance rightsizing.
3. **Introduce Usage Caps or Overage Tiers for `Power_User` Accounts:** Restructure `Starter` and `Pro` plans where heavy API usage drives negative net margins (`Account_055`, `Account_042`, `Account_014`).
4. **Block Untagged Resource Provisioning via CI/CD Policy (`$269.49K` Shadow Spend):** Enforce mandatory `Owner_Team` and `Environment` tags at Terraform/IaC deployment time to bring tag compliance from `86.11%` to `100%`.

---

## Repository Structure

```text
cloud-finops-ai-analytics/
├── README.md
├── assets/
│   ├── 01_executive_overview.png
│   ├── 02_cloud_waste_governance.png
│   └── 03_ai_unit_economics_simulation.png
├── etl/
│   ├── load_finops_to_sql.py
│   └── requirements.txt
├── sql/
│   ├── schema_ddl.sql
│   └── reconciliation_queries.sql
└── powerbi/
    ├── PulseAI_FinOps_Suite.pbix
    ├── PulseAI_FinOps_Suite.pdf
    ├── measures.dax
    └── pulseai_dark_theme.json
```

---

## Setup & Reproduction

1. **Clone the Repository:**
   ```bash
   git clone https://github.com/<your-username>/cloud-finops-ai-analytics.git
   cd cloud-finops-ai-analytics
   ```
2. **Initialize MySQL Schema & Run Python ETL:**
   ```bash
   pip install -r etl/requirements.txt
   mysql -u root -p < sql/schema_ddl.sql
   python etl/load_finops_to_sql.py
   ```
3. **Open in Power BI Desktop:**
   * Launch `powerbi/PulseAI_FinOps_Suite.pbix`.
   * Update your local MySQL server credentials under **Transform data → Data source settings** and click **Refresh**.
