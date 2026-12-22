import pytest
from conftest import need

EXPECTED = {
    "health": "ok", "rows_changed": 17, "pages": 2,
    "booking_44.user_id": 5, "booking_44.listing_id": 2, "booking_44.status": "pending",
}


@pytest.mark.parametrize("key", EXPECTED)
def test_answer(answers, key):
    value = answers
    for part in key.split("."):
        value = value.get(part) if isinstance(value, dict) else None
    need(value is not None, f"{key} is still empty")
    need(str(value) == str(EXPECTED[key]), f"{key} is not {value}. Look at the API's answer again")
