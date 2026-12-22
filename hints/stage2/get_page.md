## Hint 1

`requests.get` builds the address for you: give it the part before `?`, and a dict called `params` for the rest.

## Hint 2

`updated_from` is `day.isoformat()`. `updated_to` is the next day: `(day + timedelta(days=1)).isoformat()`. Without `raise_for_status()`, a 400 looks like a good answer.

## Hint 3

`response = requests.get(f"{api_url}/v1/bookings", params={"updated_from": ..., "updated_to": ..., "page": page}, timeout=10)`, then `response.raise_for_status()`, then `return response.json()`.
