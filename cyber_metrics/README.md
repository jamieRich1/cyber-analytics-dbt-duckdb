# Cyber Security Analytics: Brute Force Detection Pipeline
 
A modern Analytics Engineering project demonstrating a **Medallion Architecture** using **dbt-core** and **DuckDB**. This pipeline transforms 10,000 synthetic security logs into actionable threat intelligence by identifying high-velocity login attacks.
 
---

## Tech Stack
 
| Tool | Purpose |
|---|---|
| **DuckDB** | In-process OLAP database |
| **dbt-core** | Data transformation and testing |
| **Python 3.x** | Synthetic data generation via `Faker` |
| **PyCharm Professional** | IDE with dbt integration |
 
---
 
## Architecture
 
This project follows the **Medallion Architecture** to ensure clean data lineage and separation of concerns:
 
```
Raw (Bronze) → Staging (Silver) → Marts (Gold)
```
 
**Bronze — Seeds:** 10,000 synthetic network logs generated via Python and loaded using `dbt seed`.
 
**Silver — Staging:** Raw data is cleaned, renamed, and explicitly type-cast (e.g. `VARCHAR` → `TIMESTAMP`) to produce a reliable, standardised source of truth.
 
**Gold — Marts:** Business logic layer where threat detection occurs using window function analytics.
 
---
 
## How It Works
 
Rather than simple aggregations, this project uses the **`LAG()` window function** to calculate the exact time difference between sequential failed login attempts per user and IP address. This allows the model to distinguish between:
 
| Seconds Between Failures | Classification |
|---|---|
| `NULL` | First failure — excluded from output |
| `≤ 5 seconds` | `CRITICAL: BOT SPEED DETECTED` |
| `≤ 60 seconds` | `WARNING: SUSPICIOUS VELOCITY` |
| `> 60 seconds` | Normal human speed — excluded from output |
 
Only genuinely suspicious rows are materialised in the final table, keeping the output clean and actionable.
 
---
 
## Lineage Graph
 
![Project Lineage](lineage.png)
 
---
 
## Data Quality Tests
 
The `schema.yml` enforces the following contracts on the marts layer:
 
- `username` — not null
- `threat_level` — accepted values only (no unexpected classifications)
 
---
 
## How to Run
 
### Prerequisites
 
```bash
pip install dbt-core dbt-duckdb faker pandas
```
 
### Steps
 
```bash
# 1. Generate 10,000 synthetic log events
python generate_data.py
 
# 2. Load seed data into DuckDB
dbt seed --full-refresh
 
# 3. Build the staging and marts models
dbt run
 
# 4. Run data quality tests
dbt test
```
 
Or in a single command:
 
```bash
python generate_data.py && dbt seed --full-refresh && dbt run && dbt test
```
 
> **Note:** DuckDB only allows one connection at a time. If you have the database open in PyCharm's database panel, disconnect it before running dbt commands.
 
---
 
## Sample Output
 
```sql
SELECT user_account, ip_address, threat_level, seconds_since_last_failure
FROM main.fct_brute_force_warnings
ORDER BY seconds_since_last_failure ASC
LIMIT 5;
```
 
| user_account | ip_address | threat_level | seconds_since_last_failure |
|---|---|---|---|
| admin_01 | 203.45.12.88 | CRITICAL: BOT SPEED DETECTED | 2 |
| system | 91.234.56.1 | CRITICAL: BOT SPEED DETECTED | 3 |
| j_mason | 178.23.45.9 | WARNING: SUSPICIOUS VELOCITY | 30 |
 
---
 
## .gitignore
 
```
seeds/raw_network_logs.csv
target/
dbt_packages/
logs/
*.duckdb
*.duckdb.wal
```