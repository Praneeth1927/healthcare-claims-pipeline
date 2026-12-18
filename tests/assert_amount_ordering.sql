-- Singular test: claim dollars must satisfy
--   paid_amount <= allowed_amount <= billed_amount
-- for every claim. Returns rows only when the invariant is violated,
-- so a passing test returns zero rows.
select
    claim_id,
    billed_amount,
    allowed_amount,
    paid_amount
from {{ ref('stg_claims') }}
where paid_amount > allowed_amount
   or allowed_amount > billed_amount
