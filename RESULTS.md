# Results — Healthcare Claims Pipeline

> All data in this project is **100% synthetic**, generated with Python + Faker
> (seed 42). No real patient, member, or provider data is used anywhere.

## dbt build outcome

```
dbt build  →  PASS=52  WARN=0  ERROR=0  SKIP=0  TOTAL=52
  3 seeds · 9 models (3 staging views, 6 mart tables) · 40 data tests — all passing
```

Verified against `target/run_results.json`: 12 nodes `success` (3 seeds + 9 models),
40 tests `pass`.

## Row counts per model

| Layer | Model | Rows |
|---|---|---|
| Raw (seed) | claims | 50,000 |
| Raw (seed) | members | 2,000 |
| Raw (seed) | providers | 150 |
| Staging | stg_claims | 50,000 |
| Staging | stg_members | 2,000 |
| Staging | stg_providers | 150 |
| Mart | fct_claims | 50,000 |
| Mart | dim_members | 2,000 |
| Mart | dim_providers | 150 |
| Mart | mart_claims_monthly_trends | 48 (24 months × 2 claim types) |
| Mart | mart_denial_analysis | 21 (5 reasons + 12 specialties + 4 plan types) |
| Mart | mart_member_utilization | 3,995 member-years |

## Headline metrics (queried from the built DuckDB marts)

| Metric | Value |
|---|---|
| Total claims | 50,000 (37,606 Medical / 12,394 Pharmacy) |
| Claim status mix | Paid 85.88% · Denied 10.18% · Pending 3.95% |
| **Overall denial rate** | **10.18%** (5,089 denied) |
| Total billed | $19,998,156.87 |
| Total allowed | $13,995,212.37 |
| **Total paid** | **$10,253,468.92** |
| **Average paid per claim** | **$205.07** |
| **PMPM cost** (total paid ÷ member-months) | **$255.95** (2024: $291.96 · 2025: $226.78) |
| **Top specialty by paid amount** | **Internal Medicine — $1,928,091.40** (8,196 claims), then Family Medicine $1,909,357.01 |
| High-cost members flagged (top 5% per year) | 100 in 2024, 100 in 2025 |

### Top 3 denial reasons

| Denial reason | Denied claims | % of all denials | Billed $ at risk |
|---|---|---|---|
| Missing Authorization | 1,571 | 30.87% | $636,644.35 |
| Coding Error | 1,293 | 25.41% | $507,822.50 |
| Eligibility | 904 | 17.76% | $379,217.81 |

(Remaining: Duplicate Claim 755 · Timely Filing 566.)

### Denial rate by plan type

| Plan | Claims | Denial rate |
|---|---|---|
| EPO | 7,769 | 10.85% |
| HMO | 11,800 | 10.58% |
| PPO | 20,413 | 9.98% |
| HDHP | 10,018 | 9.58% |

## Data quality tests (40, all passing)

- **unique + not_null** on all primary keys (claims, members, providers, fct_claims, dims)
- **accepted_values** on claim_status (Paid/Denied/Pending), claim_type (Medical/Pharmacy),
  plan_type, network_status, gender, member age band, denial-analysis dimension
- **relationships**: every claim's member_id and provider_id resolves to a member/provider
- **Singular test** `assert_amount_ordering`: paid_amount ≤ allowed_amount ≤ billed_amount
  holds for all 50,000 claims
