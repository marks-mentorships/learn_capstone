select d.city, count(*) as bookings, sum(f.nights) as nights
from analytics.fct_bookings as f
join analytics.dim_listings as d on d.listing_id = f.listing_id
group by d.city
order by d.city
