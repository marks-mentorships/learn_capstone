select l.city, c.commission_pct, count(*) as listings
from analytics.stg_listings as l
join analytics.stg_cities as c on c.city = l.city
group by l.city, c.commission_pct
order by l.city
