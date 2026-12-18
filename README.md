# Healthcare Claims Analytics Pipeline

An end-to-end analytics engineering project: synthetic healthcare claims data
generated in Python, modeled with **dbt + DuckDB** into staging, fact/dimension,
and business marts — with a full dbt test suite covering keys, value domains,
referential integrity, and a financial invariant (paid ≤ allowed ≤ billed).

> ⚠️ **All data is synthetic.** Members, providers, and claims are generated with
> Faker and random distributions (seed 42, fully reproducible). No real patient
> or claims data is used.

## What it shows

- **Data generation** — realistic claims distributions: lognormal billed amounts,
  allowed/paid ratios, ~10% denials with weighted denial reasons, out-of-network
  denial uplift, high-utilizer member weighting
- **dbt modeling** — layered architecture (raw → staging → marts), seeds as raw
  sources, views for staging, tables for marts
- **Testing** — 40 dbt tests: unique/not_null, accepted_values, relationships,
  plus a singular test enforcing paid ≤ allowed ≤ billed
- **Healthcare analytics** — denial analysis (reason / specialty / plan type),
  monthly paid trends, member utilization and PMPM cost, high-cost member flagging

## Architecture

```
generate_data.py (Python + Faker, seed 42)
        │
        ▼
data/raw/  members.csv (2,000) · providers.csv (150) · claims.csv (50,000)
        │  loaded as dbt seeds
        ▼
staging/   stg_members · stg_providers · stg_claims        (views, cleaned/typed)
        │
        ▼
marts/     fct_claims · dim_members · dim_providers        (tables)
           mart_claims_monthly_trends                      (month × claim type)
           mart_denial_analysis                            (reason / specialty / plan)
           mart_member_utilization                         (PMPM, high-cost flag)
```

## Dataset

| Table | Grain | Notes |
|---|---|---|
| members | 1 row / member | gender, birth year, state, plan type (PPO/HMO/EPO/HDHP), enrollment span |
| providers | 1 row / provider | name, specialty (12), state, in/out-of-network |
| claims | 1 row / claim | 24 months (Jan 2024–Dec 2025), Medical/Pharmacy, ICD-10 diagnosis, CPT-style procedure, billed/allowed/paid, status + denial reason |

## How to run

```bash
# 1. Set up (one time)
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. Generate the synthetic raw data
.venv/bin/python generate_data.py

# 3. Build and test everything (seeds + models + 40 tests)
.venv/bin/dbt build

# 4. Explore
.venv/bin/python -c "import duckdb; print(duckdb.connect('healthcare_claims.duckdb', read_only=True).execute('select * from mart_denial_analysis').fetchall())"
.venv/bin/dbt docs generate && .venv/bin/dbt docs serve   # optional lineage/docs
```

Headline results from the current build are in [RESULTS.md](RESULTS.md).

## Tech stack

Python · Faker · dbt-core 1.12 · dbt-duckdb · DuckDB · SQL

## Key findings (synthetic data)

- Overall denial rate **10.18%**; top denial driver is **Missing Authorization**
  (30.9% of denials, ~$637K billed at risk)
- **PMPM cost $255.95** across 40,061 member-months
- Internal Medicine and Family Medicine together account for ~37% of paid dollars
