"""Generate stack/source/: the app's exports and the booking change log behind the stub API.

Seeded and free of the clock, so every run writes the same bytes. The files are committed;
learners never run this. Rebuild with: uv run python tools/generate_source.py
"""

import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "stack" / "source"
FIRST, DAYS = date(2020, 1, 1), 91  # 2020-01-01 to 2020-03-31
END = datetime(2020, 4, 1)
CITIES = [("Hanoi", 45), ("Saigon", 35), ("Da Nang", 25), ("Hoi An", 15)]
COUNTRIES = ["VN", "VN", "VN", "KR", "JP", "FR", "US", "AU"]
TARGET_CENTS = {"paid": 120_000_000, "pending": 15_000_000}  # 1.20M and 0.15M, as in the comic

rng = random.Random(44)


def write(name: str, header: list[str], rows: list[tuple], delimiter: str = ",") -> None:
    with open(OUT / name, "w", newline="") as f:
        writer = csv.writer(f, delimiter=delimiter, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def iso(ts: datetime | None) -> str:
    return ts.strftime("%Y-%m-%dT%H:%M:%SZ") if ts else ""


def make_listings() -> list[tuple]:
    cities = [city for city, n in CITIES for _ in range(n)]
    rng.shuffle(cities)
    cities[1] = "Hanoi"  # listing 2, the one booked in row 44
    rows = []
    for i, city in enumerate(cities, 1):
        name = f"{rng.choice(['Lake', 'Garden', 'Old Quarter', 'River', 'Rooftop', 'Lantern'])} {rng.choice(['Room', 'House', 'Studio', 'Loft'])} {i}"
        rows.append((i, name, city, f"{rng.randrange(44, 123, 2)}.00", f"2019-{rng.randint(10, 12)}-{rng.randint(1, 28):02d}"))
    return rows


def make_users() -> list[tuple]:
    return [(i, f"guest_{i:04d}", rng.choice(COUNTRIES), f"2019-{rng.randint(10, 12)}-{rng.randint(1, 28):02d}")
            for i in range(1, 1501)]


def make_events(listings: list[tuple]) -> list[tuple]:
    bookings = []
    booking_id = 0
    for d in range(DAYS):
        day = datetime.combine(FIRST + timedelta(days=d), datetime.min.time())
        n = 14 if d < 4 else 14 + round((d - 3) * 1.25)
        for second in sorted(rng.sample(range(6 * 3600, 23 * 3600), n)):
            booking_id += 1
            created = day + timedelta(seconds=second)
            listing = rng.randint(1, len(listings))
            nights = rng.choice([1, 2, 2, 3, 3, 4, 5])
            outcome = rng.choices(["paid", "pending", "cancelled", "refunded"], [82, 9, 7, 5])[0]
            paid = created + (timedelta(minutes=rng.randint(2, 30)) if rng.random() < 0.6
                              else timedelta(hours=rng.randint(12, 72)))
            user, lead = rng.randint(1, 1500), rng.randint(3, 60)
            if booking_id == 44:  # user 5 books listing 2 on 2020-01-04 and pays the next day
                user, listing, outcome, nights = 5, 2, "paid", 2
                paid = created + timedelta(days=1)
            if paid >= END and outcome in ("paid", "refunded"):
                outcome = "pending"
            changed = paid + timedelta(hours=rng.randint(12, 240)) if outcome == "refunded" \
                else created + timedelta(hours=rng.randint(6, 72))
            if changed >= END and outcome == "refunded":
                outcome = "paid"
            if changed >= END and outcome == "cancelled":
                outcome = "pending"
            check_in = (created + timedelta(days=lead)).date()
            if outcome == "pending":  # guests who pay on arrival: the stay is still ahead
                check_in = max(check_in, date(2020, 4, 1) + timedelta(days=rng.randint(0, 40)))
            cents = nights * int(float(listings[listing - 1][3])) * 100
            bookings.append([booking_id, user, listing, check_in, nights, cents, outcome, created, paid, changed])

    # The service fee makes the paid and pending totals land exactly on the comic's numbers.
    for status, target in TARGET_CENTS.items():
        group = [b for b in bookings if b[6] == status]
        fee, extra = divmod(target - sum(b[5] for b in group), len(group))
        assert 0 < fee < 4000, (status, fee)
        for i, b in enumerate(group):
            b[5] += fee + (1 if i < extra else 0)

    events = []
    for bid, user, listing, check_in, nights, cents, outcome, created, paid, changed in bookings:
        def event(status, paid_at, at):
            events.append((bid, user, listing, check_in.isoformat(), nights, f"{cents // 100}.{cents % 100:02d}",
                           status, iso(created), iso(paid_at), iso(at)))
        event("pending", None, created)
        if outcome in ("paid", "refunded"):
            event("paid", paid, paid)
        if outcome == "refunded":
            event("refunded", paid, changed)
        if outcome == "cancelled":
            event("cancelled", None, changed)
    return sorted(events, key=lambda e: (e[9], e[0]))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    listings = make_listings()
    write("listings.csv", ["listing_id", "listing_name", "city", "nightly_price", "listed_on"], listings)
    write("users.csv", ["user_id", "username", "country", "signed_up_on"], make_users())
    # Kept by hand: a typo, decimal commas, and Hanoi three times.
    write("city_sheet.csv", ["city", "region", "commission_pct"], [
        ("Hanoi", "North", "12.5"), ("Hanio", "North", "12,5"), ("Hanoi", "North", "12.5"),
        ("Da Nang", "Central", "10"), ("Hoi An", "Central", "9,5"), (" Saigon", "South", "11"),
    ], delimiter=";")
    write("booking_events.csv", ["booking_id", "user_id", "listing_id", "check_in", "nights", "amount",
                                 "status", "created_at", "paid_at", "updated_at"], make_events(listings))


if __name__ == "__main__":
    main()
