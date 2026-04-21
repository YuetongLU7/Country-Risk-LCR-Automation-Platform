# Country Risk & LCR Automation Platform

> Automating daily regulatory risk reporting for a cross-border banking institution — replacing manual Excel/VBA workflows with a production-grade data pipeline built on Azure, dbt, Airflow, and Streamlit.

---

## Problem Statement

In a typical overseas bank branch, country risk exposure reporting is a heavily manual process:

- Risk officers consolidate raw system extracts (T24 G51 snapshots) in Excel daily
- **Ultimate debtor penetration** (e.g. forfaiting, export factoring, SPV structures) is performed manually, with no enforcement of the business rules
- **Rating-based risk transfer** calculations — determining whether guarantor-country limits should absorb part of an exposure — are error-prone and inconsistently applied
- Limit utilisation alerts are reactive, not proactive

This project automates that entire workflow end-to-end, from raw G51 system snapshots to a live regulatory dashboard with breach alerting.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          Data Sources                               │
│   T24 Core Banking System → Daily G51 Snapshot Extract (CSV)        │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     Azure Blob Storage                              │
│   Raw zone: g51_snapshots/  │  Reference zone: country_ratings/     │
└────────────────────────────┬────────────────────────────────────────┘
                             │  (ingestion via Python + SQLAlchemy)
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│              Azure Database for PostgreSQL                          │
│                                                                     │
│   schema: raw        → g51_snapshot, country_ratings, limits        │
│   schema: staging    → stg_g51, stg_ratings, stg_limits             │
│   schema: intermediate → int_country_resolution, int_risk_transfer  │
│   schema: mart       → mart_country_exposure, mart_limit_util,      │
│                         mart_lcr_ratio                              │
└────────────────────────────┬────────────────────────────────────────┘
                             │  (transformation via dbt Core)
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    Apache Airflow (Docker)                          │
│   DAG: daily_country_risk  │  DAG: daily_lcr                        │
│   Schedule: 0 7 * * 1-5    │  Breach alert → email notification     │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   Streamlit Dashboard                               │
│   Country Risk Map  │  LCR Monitor  │  Limit Breach Alerts          │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Tech Stack

| Layer | Tool | Purpose |
|---|---|---|
| Cloud Storage | Azure Blob Storage | Raw G51 snapshot landing zone |
| Database | Azure PostgreSQL Flexible Server | Analytical data warehouse |
| Transformation | dbt Core (`dbt-postgres`) | Business logic enforcement, lineage |
| Orchestration | Apache Airflow 2.x (Docker Compose) | Daily pipeline scheduling + alerting |
| Visualisation | Streamlit + Plotly | Regulatory dashboard |
| Ingestion | Python (Pandas, SQLAlchemy) | Blob → PostgreSQL load |
| Version Control | GitHub | CI, documentation |

---

## Core Business Logic

This is where the project differs from a generic data pipeline. The transformation layer encodes real regulatory rules from the CBIRC *Guidelines on Country Risk Management*.

### 1. Ultimate Debtor Penetration (`int_country_resolution`)

The raw G51 extract records the **direct counterparty** country. For certain business types, the actual risk-bearing entity is different:

| Business Type | Rule |
|---|---|
| Forfaiting, non-recourse export factoring | Risk country = ultimate overseas debtor, regardless of direct borrower's domicile |
| SPV / holding platform | Risk country = country of underlying assets |
| Overseas branch (non-independent legal entity) | Risk country = parent company's country |
| Individual client | Risk country = country of long-term residence |
| International organisations (World Bank, ADB, NDB) | Exempt from country limit consumption |
| Resource / production company with assets concentrated in one country | Risk country = that country, not registration country |
| Entity where operating country is ambiguous | Risk country = country of actual management institution |

### 2. Rating-Based Risk Transfer (`int_risk_transfer`)

An exposure can be partially transferred from the debtor's country limit to a guarantor's country limit **only when all four conditions are met**:

1. A valid guarantee / insurance / eligible collateral exists
2. The guarantor is **not** an entity of the reporting bank itself
3. The guarantor's sovereign rating is **strictly superior** (lower risk tier) than the debtor's country rating
4. For cash / quasi-cash collateral (bonds, policies): the mitigated amount consumes the **issuer's** country limit, not the pledger's

```
Exposure allocation:
  → Transferred portion   → consumes guarantor country limit
  → Retained portion      → consumes ultimate debtor country limit
```

### 3. Exposure Scope

**On-balance sheet:** principal balance, interest receivable, rental receivable, investment amount, mark-to-market of profitable derivative contracts, lease asset value

**Off-balance sheet:** guarantees × CCF, acceptances × CCF, letters of credit × CCF, loan commitments × CCF

### 4. LCR Calculation (`mart_lcr_ratio`)

```
LCR = HQLA / Net Cash Outflow ≥ 100%

HQLA:
  Level 1   × 100%
  Level 2A  × 85%
  Level 2B  × 75%
```

---

## Data Model

### Source: G51 Snapshot (`raw.g51_snapshot`)

Simulates a daily T24 system extract. Key fields:

| Field | Description |
|---|---|
| `snapshot_date` | Reporting date (daily snapshot) |
| `reporting_institution` | Branch identifier (e.g. LUX) |
| `cif_id` | Anonymised client ID |
| `main_operating_country` | Client's primary operating country / individual's country of residence |
| `g51_customer_class` | Entity classification (CORPORATE / FINANCIAL_INSTITUTION / GOVERNMENT) |
| `direct_risk_country` | Counterparty country as recorded in core system |
| `business_id` | System ID — prefix indicates instrument type (MM / LD / PDLD / MD / 2050 / 999999) |
| `principal_subject` | Account classification (e.g. Interbank Placement, Corporate Loan) |
| `business_type` | Sub-classification of instrument |
| `sovereign_claim_class` | Sovereign / Non-Sovereign / Sovereign Bond / Other Sovereign |
| `principal_balance_eur` | Principal in EUR (converted at snapshot-date FX) |
| `interest_receivable_eur` | Accrued interest in EUR |
| `ecl_provision_eur` | ECL provision balance in EUR |
| `mitigation_instrument` | Collateral / guarantee type (Head Office Guarantee, Cash Pledge, etc.) |
| `risk_transferred_country` | Country to which risk is transferred post-mitigation |
| `risk_transferred_amount_eur` | Amount transferred (EUR) |
| `off_balance_ccf_eur` | Off-balance sheet exposure × credit conversion factor |
| `cross_border_category` | Cross-border / Local |

---

## Project Structure

```
country-risk-platform/
│
├── data_generation/
│   ├── generate_g51_snapshot.py     # Simulates T24 G51 daily extract
│   ├── generate_ratings.py          # Country sovereign ratings + limits
│   └── upload_to_azure.py           # Push CSVs to Blob Storage
│
├── ingestion/
│   └── load_to_postgres.py          # Blob → PostgreSQL raw schema
│
├── dbt_project/
│   ├── dbt_project.yml
│   ├── profiles.yml
│   └── models/
│       ├── staging/
│       │   ├── stg_g51.sql
│       │   ├── stg_country_ratings.sql
│       │   └── stg_limits.sql
│       ├── intermediate/
│       │   ├── int_country_resolution.sql   # Ultimate debtor logic
│       │   └── int_risk_transfer.sql        # Mitigation transfer logic
│       └── mart/
│           ├── mart_country_exposure.sql    # Net exposure per country
│           ├── mart_limit_utilisation.sql   # Limit consumption + breach flags
│           └── mart_lcr_ratio.sql           # Daily LCR ratio
│
├── airflow/
│   └── dags/
│       ├── daily_country_risk_dag.py
│       └── daily_lcr_dag.py
│
├── app/
│   ├── dashboard.py
│   └── pages/
│       ├── 01_country_risk.py
│       ├── 02_lcr.py
│       └── 03_limit_breach.py
│
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## How to Run

### Prerequisites

- Python 3.10+
- Docker Desktop
- Azure subscription (Blob Storage + PostgreSQL)

### 1. Clone & install dependencies

```bash
git clone https://github.com/YuetongLU7/country-risk-platform.git
cd country-risk-platform
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Fill in your Azure PostgreSQL credentials and Blob Storage connection string
```

### 3. Generate simulated data

```bash
python data_generation/generate_g51_snapshot.py
python data_generation/generate_ratings.py
python data_generation/upload_to_azure.py
```

### 4. Load to PostgreSQL

```bash
python ingestion/load_to_postgres.py
```

### 5. Run dbt transformations

```bash
cd dbt_project
dbt deps
dbt run
dbt test
dbt docs generate && dbt docs serve
```

### 6. Start Airflow (Docker)

```bash
docker-compose up -d
# Access Airflow UI at http://localhost:8080
```

### 7. Launch dashboard

```bash
streamlit run app/dashboard.py
```

---

## Status

| Module | Status |
|---|---|
| G51 data simulation | ✅ Complete |
| Country ratings & limits | ✅ Complete |
| Azure Blob ingestion | ✅ Complete |
| PostgreSQL raw schema | ✅ Complete |
| dbt staging layer | 🚧 In Progress |
| Ultimate debtor resolution | 🚧 In Progress |
| Risk transfer logic | 🚧 In Progress |
| LCR mart | 🚧 In Progress |
| Airflow DAGs | 🔲 Planned |
| Streamlit dashboard | 🔲 Planned |

---

## Regulatory Reference

- CBIRC *Guidelines on the Country Risk Management of Banking Institutions* (银行业金融机构国别风险管理指引)
- Basel Committee on Banking Supervision — *Principles for the Management and Supervision of Interest Rate Risk*
- Basel III LCR framework

---

## Author

**Yuetong LU** — Civil Engineer of Mines, Mines Nancy  
[linkedin.com/in/yuetong-lu](https://linkedin.com/in/yuetong-lu) · yuetong1113lu@gmail.com