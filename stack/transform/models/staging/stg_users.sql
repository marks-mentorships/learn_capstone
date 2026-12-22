-- Given: the worked example from the staging lesson. One row per user.
select
    cast(user_id as integer) as user_id,
    username,
    country,
    cast(signed_up_on as date) as signed_up_on
from {{ source('raw', 'users') }}
