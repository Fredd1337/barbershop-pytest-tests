from concurrent.futures import ThreadPoolExecutor

from support.booking_api import BookingApi
from support.data import customer, date_offset, monday, slot_start


def test_q01_03_concurrent_requests_produce_one_booking_and_one_conflict(
    api: BookingApi,
) -> None:
    day = monday(0)
    starts_at = slot_start(day, "10:00")
    assert starts_at in api.available_starts(day)

    with ThreadPoolExecutor(max_workers=2) as pool:
        attempts = [
            pool.submit(api.reserve, day, "10:00", customer()) for _ in range(2)
        ]
        saved, conflict = sorted(
            (attempt.result() for attempt in attempts),
            key=lambda response: response.status_code,
        )
    assert (saved.status_code, conflict.status_code) == (201, 409)
    assert saved.json()["startsAt"] == starts_at
    assert saved.json()["status"] == "CONFIRMED"
    assert conflict.json()["error"]["code"] == "SLOT_UNAVAILABLE"
    assert starts_at not in api.available_starts(day)


def test_q01_04_service_may_end_at_closing_but_cannot_cross_a_break(
    api: BookingApi,
) -> None:
    day = monday(0)
    starts = api.available_starts(day)
    assert slot_start(day, "12:15") in starts
    assert slot_start(day, "12:30") not in starts

    rejected = api.reserve(day, "12:30", customer())
    assert rejected.status_code == 409
    assert rejected.json()["error"]["code"] == "SLOT_UNAVAILABLE"
    accepted = api.reserve(day, "12:15", customer())
    assert accepted.status_code == 201
    assert accepted.json()["endsAt"] == slot_start(day, "13:00")


def test_q01_05_rejects_malformed_and_past_booking_dates(api: BookingApi) -> None:
    malformed = api.slots("not-a-date")
    assert malformed.status_code == 400
    assert malformed.json()["error"]["code"] == "INVALID_QUERY"

    past = date_offset(-1)
    for response in (api.slots(past), api.reserve(past, "10:00", customer())):
        assert response.status_code == 400
        assert response.json()["error"]["code"] == "DATE_OUT_OF_RANGE"
