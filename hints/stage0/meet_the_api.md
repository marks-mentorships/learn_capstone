## Hint 1

The API tab must stay open. If `curl` says `Couldn't connect to server` or `Connection refused`, the API is not running.

## Hint 2

`total` and `total_pages` are at the top of the answer, above `data`. The list is in `data`, ordered by `booking_id`: look for booking 44 there.

## Hint 3

Search the answer for `"booking_id": 44`. It is on page 1. Copy `user_id`, `listing_id` and `status` from that block. The status is the one at the end of 4 January, before the guest paid.
