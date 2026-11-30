# PulseAI FinOps & AI Cost Optimization Suite

An end-to-end Cloud FinOps and AI API Unit Economics analytics platform built with **Python**, **MySQL (Star Schema)**, and **Microsoft Power BI**. Designed for a B2B SaaS company (`PulseAI`) to diagnose gross margin compression caused by idle cloud infrastructure, untagged shadow spend, and over-provisioned flagship LLM API calls.

---

## Executive Findings ($2.96M Total Spend Audited | Jan 2025 – Nov 2026)

| Metric | Baseline Value | Key Operational Insight |
| :--- | :---: | :--- |
| **Total Infra & AI Spend** | **$2.96M** | `$1.94M` Cloud Infrastructure + `$1.02M` AI API Token Spend |
| **Total Subscription MRR** | **$4.69M** | Fixed recurring revenue compressed from `~53%` to `~18%` monthly gross margin |
| **Baseline Gross Margin** | **36.83%** | Steady erosion driven by rising AI token consumption |
| **Idle Cloud Waste** | **$374.89K** (`19.33%`) | Concentrated in low-CPU (`~20%`) `Dev` and `Staging` `EC2`, `RDS`, and `EKS` clusters |
| **Untagged Shadow Spend** | **$269.49K** (`86.11%` tagged) | Unallocated `Dev` resources lacking FinOps ownership tags |
| **Simple Flagship AI Spend** | **$447.86K** (`43.7%` of AI) | Simple classification/extraction tasks routed to expensive `Flagship` models |
| **Simulated Routing Savings** | **$220.65K** (at `50%` shift) | Lifts overall company Gross Margin by **+470 bps** (`36.83%` → `41.53%`) |

---

## Dashboard Walkthrough

### 1. Executive Overview
Tracks total infrastructure + AI spend against subscription MRR, highlighting monthly gross margin compression, AI spend distribution by customer tier (`Pro`, `Enterprise`, `Starter`), and untagged shadow spend by cloud service.

![Executive Overview](assets/01_executive_overview.png)

### 2. Cloud Waste & Governance
Audits `$1.94M` in cloud spend across AWS/Azure/GCP services (`EC2`, `RDS`, `EKS`, `Lambda`, `S3`), isolating idle capacity via CPU utilization scatter clustering (`20%` Dev/Staging vs. `62%` Prod), tag compliance by engineering team, and a resource-level audit matrix.

![Cloud Waste & Governance](assets/02_cloud_waste_governance.png)

### 3. AI Unit Economics & Model Routing Simulator
Features an interactive **What-If Parameter Slider (`Simple-to-Economy Shift %`)** that dynamically recalculates AI spend, routing savings, and gross margin when shifting simple tasks from `Flagship` to `Economy` models, alongside a customer-level margin audit surfacing loss-making `Power_User` accounts.

![AI Unit Economics & Simulation](assets/03_ai_unit_economics_simulation.png)

---

## Architecture & Tech Stack

* **ETL Pipeline (`etl/load_finops_to_sql.py`):** Python (`pandas`, `SQLAlchemy`, `PyMySQL`) data ingestion, validation, and batch loading into MySQL.
* **Data Warehouse (`sql/schema_ddl.sql`):** Normalized Star Schema (`dim_date`, `dim_customer`, `dim_cloud_service`, `dim_ai_model`, `fact_cloud_billing`, `fact_ai_api_usage`).
* **Semantic Layer & BI (`powerbi/`):** Custom dark-slate JSON theme (`#0F172A` / `#1E293B`), dynamic DAX What-If simulation measures, conditional formatting rules, and cross-page filtering.

---

## How to Run Locally

1. **Database & ETL:**
   ```bash
   pip install -r etl/requirements.txt
   mysql -u root -p < sql/schema_ddl.sql
   python etl/load_finops_to_sql.py
