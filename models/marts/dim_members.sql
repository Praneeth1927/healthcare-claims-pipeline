-- Dimension: one row per member with demographics, plan, and enrollment span.
select
    member_id,
    gender,
    birth_year,
    age_as_of_2025,
    age_band,
    state,
    plan_type,
    enrollment_start,
    enrollment_end,
    coalesce(enrollment_end, date '2025-12-31') as enrollment_end_effective,
    (enrollment_end is null) as is_actively_enrolled
from {{ ref('stg_members') }}
