select city, count(*) as listings
from raw.listings
group by city
order by listings desc
