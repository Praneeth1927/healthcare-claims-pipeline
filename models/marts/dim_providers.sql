-- Dimension: one row per provider.
select
    provider_id,
    provider_name,
    specialty,
    state,
    network_status,
    (network_status = 'In-Network') as is_in_network
from {{ ref('stg_providers') }}
