from dataclasses import asdict
from datetime import date

from httpx import Client, Response

from constants.booking import LOCATION_ID, OWNER_ID, SERVICE_ID
from helpers.booking.time import slot_start
from models.booking import Contact


class BookingModel:
    def __init__(self, client: Client) -> None:
        self.client = client

    def _query(self, day: date | str, barber_id: int) -> dict[str, str | int]:
        return {
            "date": str(day),
            "barberId": barber_id,
            "locationId": LOCATION_ID,
            "serviceId": SERVICE_ID,
        }

    def slots(self, day: date | str, barber_id: int = OWNER_ID) -> Response:
        return self.client.get("/api/booking/slots", params=self._query(day, barber_id))

    def available_starts(self, day: date, barber_id: int = OWNER_ID) -> list[str]:
        response = self.slots(day, barber_id)
        response.raise_for_status()
        return [slot["startsAt"] for slot in response.json()["slots"]]

    def reserve(
        self, day: date, time: str, contact: Contact, barber_id: int = OWNER_ID
    ) -> Response:
        return self.reserve_at(day, slot_start(day, time), contact, barber_id)

    def reserve_at(
        self, day: date, starts_at: str, contact: Contact, barber_id: int = OWNER_ID
    ) -> Response:
        return self.client.post(
            "/api/booking/appointments",
            json={
                **self._query(day, barber_id),
                **asdict(contact),
                "startsAt": starts_at,
            },
        )

    def seed_appointment(
        self, day: date, time: str, contact: Contact, barber_id: int
    ) -> int:
        response = self.reserve(day, time, contact, barber_id)
        assert response.status_code == 201, (
            f"Could not create appointment fixture for barber {barber_id} at {day} {time}: "
            f"HTTP {response.status_code}."
        )
        return int(response.json()["id"])
