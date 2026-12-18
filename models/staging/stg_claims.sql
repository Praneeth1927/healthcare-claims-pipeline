-- Staging: one row per raw claim, cleaned and typed.
-- Source: raw claims seed (data/raw/claims.csv) — synthetic data.
select
    claim_id,
    member_id,
    provider_id,
    cast(service_date as date)            as service_date,
    claim_type,
    diagnosis_code,
    procedure_code,
    cast(billed_amount as decimal(12,2))  as billed_amount,
    cast(allowed_amount as decimal(12,2)) as allowed_amount,
    cast(paid_amount as decimal(12,2))    as paid_amount,
    claim_status,
    nullif(trim(denial_reason), '')       as denial_reason
from {{ ref('claims') }}
