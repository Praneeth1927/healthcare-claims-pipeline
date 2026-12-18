-- Mart: denial analysis sliced three ways in one table.
--   analysis_dimension = 'denial_reason' -> denied claims + billed dollars at risk, by reason
--   analysis_dimension = 'specialty'     -> denial rate within each specialty
--   analysis_dimension = 'plan_type'     -> denial rate within each plan type
-- For denial_reason rows, total_claims is all denied claims (share-of-denials view);
-- for specialty / plan_type rows, total_claims is all claims in that segment.
with by_reason as (
    select
        'denial_reason' as analysis_dimension,
        denial_reason   as dimension_value,
        count(*)        as total_claims,
        count(*)        as denied_claims,
        1.0             as denial_rate,
        round(sum(billed_amount), 2)  as total_billed,
        round(sum(allowed_amount), 2) as total_allowed
    from {{ ref('fct_claims') }}
    where is_denied
    group by denial_reason
),
by_specialty as (
    select
        'specialty' as analysis_dimension,
        specialty   as dimension_value,
        count(*)    as total_claims,
        sum(case when is_denied then 1 else 0 end) as denied_claims,
        round(sum(case when is_denied then 1 else 0 end) * 1.0 / count(*), 4) as denial_rate,
        round(sum(billed_amount), 2)  as total_billed,
        round(sum(allowed_amount), 2) as total_allowed
    from {{ ref('fct_claims') }}
    group by specialty
),
by_plan as (
    select
        'plan_type' as analysis_dimension,
        plan_type   as dimension_value,
        count(*)    as total_claims,
        sum(case when is_denied then 1 else 0 end) as denied_claims,
        round(sum(case when is_denied then 1 else 0 end) * 1.0 / count(*), 4) as denial_rate,
        round(sum(billed_amount), 2)  as total_billed,
        round(sum(allowed_amount), 2) as total_allowed
    from {{ ref('fct_claims') }}
    group by plan_type
)
select * from by_reason
union all
select * from by_specialty
union all
select * from by_plan
