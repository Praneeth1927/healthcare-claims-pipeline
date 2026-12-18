-- Staging: one row per member, cleaned and typed.
-- Source: raw members seed (data/raw/members.csv) — synthetic data.
select
    member_id,
    gender,
    cast(birth_year as integer)              as birth_year,
    2025 - cast(birth_year as integer)       as age_as_of_2025,
    case
        when 2025 - cast(birth_year as integer) < 18  then '0-17'
        when 2025 - cast(birth_year as integer) < 35  then '18-34'
        when 2025 - cast(birth_year as integer) < 50  then '35-49'
        when 2025 - cast(birth_year as integer) < 65  then '50-64'
        else '65+'
    end                                      as age_band,
    state,
    plan_type,
    cast(enrollment_start as date)           as enrollment_start,
    cast(nullif(trim(cast(enrollment_end as varchar)), '') as date) as enrollment_end
from {{ ref('members') }}
