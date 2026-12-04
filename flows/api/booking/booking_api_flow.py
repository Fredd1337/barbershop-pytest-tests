from concurrent.futures import ThreadPoolExecutor
from datetime import date

from api_methods.booking.booking_model import BookingModel
from constants.booking import OTHER_ID, OWNER_ID
from helpers.booking.time import date_offset, slot_start
from models.booking import StaffAppointment
from test_data.booking import ACCESS_CHECK_START, customer


class BookingApiFlow:
    def __init__(self, api: BookingModel, day: date) -> None:
        self._api = api
        self._day = day

    def seed_staff_appointments(self) -> tuple[StaffAppointment, StaffAppointment]:
        own = customer()
        other = customer()
        own_id = self._api.seed_appointment(
            self._day, ACCESS_CHECK_START, own, OWNER_ID
        )
        other_id = self._api.seed_appointment(
            self._day, ACCESS_CHECK_START, other, OTHER_ID
        )
        return StaffAppointment(own_id, own), StaffAppointment(other_id, other)

    def first_available_start(self) -> str:
        starts = self._api.available_starts(self._day)
        assert starts, f"No available booking slots on {self._day}."
        return starts[0]

    def expect_unavailable(self, starts_at: str) -> None:
        assert starts_at not in self._api.available_starts(self._day)

    def expect_one_reservation_wins(self, starts_at: str) -> None:
        with ThreadPoolExecutor(max_workers=2) as pool:
            attempts = [
                pool.submit(self._api.reserve_at, self._day, starts_at, customer())
                for _ in range(2)
            ]
            saved, conflict = sorted(
                (attempt.result() for attempt in attempts),
                key=lambda response: response.status_code,
            )

        assert (saved.status_code, conflict.status_code) == (201, 409)
        assert saved.json()["startsAt"] == starts_at
        assert saved.json()["status"] == "CONFIRMED"
        assert conflict.json()["error"]["code"] == "SLOT_UNAVAILABLE"

    def expect_break_availability(
        self, last_valid_start: str, overlapping_start: str
    ) -> None:
        starts = self._api.available_starts(self._day)
        assert slot_start(self._day, last_valid_start) in starts
        assert slot_start(self._day, overlapping_start) not in starts

    def expect_overlapping_reservation_rejected(self, time: str) -> None:
        response = self._api.reserve(self._day, time, customer())
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "SLOT_UNAVAILABLE"

    def expect_reservation_ends_at(self, time: str, end: str) -> None:
        response = self._api.reserve(self._day, time, customer())
        assert response.status_code == 201
        assert response.json()["endsAt"] == slot_start(self._day, end)

    def expect_malformed_date_rejected(self) -> None:
        response = self._api.slots("not-a-date")
        assert response.status_code == 400
        assert response.json()["error"]["code"] == "INVALID_QUERY"

    def expect_past_date_rejected(self) -> None:
        past = date_offset(-1)
        for response in (
            self._api.slots(past),
            self._api.reserve(past, "10:00", customer()),
        ):
            assert response.status_code == 400
            assert response.json()["error"]["code"] == "DATE_OUT_OF_RANGE"
