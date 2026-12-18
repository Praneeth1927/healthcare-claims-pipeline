-- Mart: monthly claims trend by claim type — volume, dollars, denial rate.
select
    service_month,
    claim_type,
    count(*)                                        as claim_count,
    round(sum(billed_amount), 2)                    as total_billed,
    round(sum(allowed_amount), 2)                   as total_allowed,
    round(sum(paid_amount), 2)                      as total_paid,
    round(avg(paid_amount), 2)                      as avg_paid_per_claim,
    sum(case when is_denied then 1 else 0 end)      as denied_claims,
    round(
        sum(case when is_denied then 1 else 0 end) * 1.0 / count(*), 4
    )                                               as denial_rate
from {{ ref('fct_claims') }}
group by service_month, claim_type
order by service_month, claim_type
