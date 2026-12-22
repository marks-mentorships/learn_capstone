select distinct
    case trim(city) when 'Hanio' then 'Hanoi' else trim(city) end as city,
    region,
    cast(replace(commission_pct, ',', '.') as decimal(4, 1)) as commission_pct
from {{ source('raw', 'city_sheet') }}
