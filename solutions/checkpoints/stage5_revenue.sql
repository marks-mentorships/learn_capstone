select
    sum(amount) filter (where status = 'paid') as marketing,
    sum(amount) filter (where status in ('paid', 'pending')) as sales,
    sum(revenue) as agreed
from analytics.fct_bookings
