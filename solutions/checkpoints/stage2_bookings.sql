select substr(created_at, 1, 10) as created_day, count(*) as bookings
from raw.bookings
where created_at < '2020-01-08'
group by created_day
order by created_day
