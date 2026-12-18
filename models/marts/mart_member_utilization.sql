-- Mart: per-member, per-year utilization and cost.
-- member_months = months enrolled within that service year (from enrollment span).
-- pmpm_cost     = total_paid / member_months  (per-member-per-month paid cost)
-- is_high_cost  = top 5% of members by total_paid within the year.
with member_year as (
    select
        f.member_id,
        f.service_year,
        count(*)               as claim_count,
        sum(case when f.is_denied then 1 else 0 end) as denied_claims,
        round(sum(f.billed_amount), 2)  as total_billed,
        round(sum(f.allowed_amount), 2) as total_allowed,
        round(sum(f.paid_amount), 2)    as total_paid
    from {{ ref('fct_claims') }} f
    group by f.member_id, f.service_year
),
with_months as (
    select
        my.*,
        greatest(
            date_diff(
                'month',
                greatest(m.enrollment_start, make_date(my.service_year, 1, 1)),
                least(m.enrollment_end_effective, make_date(my.service_year, 12, 31))
            ) + 1,
            1
        ) as member_months
    from member_year my
    join {{ ref('dim_members') }} m on m.member_id = my.member_id
)
select
    member_id,
    service_year,
    claim_count,
    denied_claims,
    total_billed,
    total_allowed,
    total_paid,
    member_months,
    round(total_paid / member_months, 2) as pmpm_cost,
    ntile(20) over (
        partition by service_year order by total_paid desc
    ) = 1 as is_high_cost
from with_months
