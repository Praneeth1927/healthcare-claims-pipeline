-- Staging: one row per provider, cleaned and typed.
-- Source: raw providers seed (data/raw/providers.csv) — synthetic data.
select
    provider_id,
    provider_name,
    specialty,
    state,
    network_status
from {{ ref('providers') }}
