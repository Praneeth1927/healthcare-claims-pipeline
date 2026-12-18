-- Fact: one row per claim, enriched with member age at service,
-- plan type, provider specialty/network, and derived measures.
select
    c.claim_id,
    c.member_id,
    c.provider_id,
    c.service_date,
    extract(year from c.service_date)         as service_year,
    date_trunc('month', c.service_date)::date as service_month,
    c.claim_type,
    c.diagnosis_code,
    c.procedure_code,
    m.plan_type,
    m.state                                   as member_state,
    p.specialty,
    p.network_status,
    extract(year from c.service_date) - m.birth_year as member_age_at_service,
    case
        when extract(year from c.service_date) - m.birth_year < 18 then '0-17'
        when extract(year from c.service_date) - m.birth_year < 35 then '18-34'
        when extract(year from c.service_date) - m.birth_year < 50 then '35-49'
        when extract(year from c.service_date) - m.birth_year < 65 then '50-64'
        else '65+'
    end                                       as member_age_band,
    c.billed_amount,
    c.allowed_amount,
    c.paid_amount,
    round(c.paid_amount / nullif(c.allowed_amount, 0), 4) as paid_ratio,
    c.claim_status,
    c.denial_reason,
    (c.claim_status = 'Denied')               as is_denied
from {{ ref('stg_claims') }} c
join {{ ref('stg_members') }} m   on m.member_id = c.member_id
join {{ ref('stg_providers') }} p on p.provider_id = c.provider_id
