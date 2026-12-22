-- Given. One row per user.
select user_id, username, country, signed_up_on
from {{ ref('stg_users') }}
