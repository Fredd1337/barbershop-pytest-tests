import os
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from secrets import randbelow
from typing import Literal
from uuid import uuid4
from zoneinfo import ZoneInfo

TIMEZONE = "Europe/Kyiv"
LOCATION_ID = SERVICE_ID = OWNER_ID = 101
OTHER_ID = 102
OWNER_NAME = "Test Barber One"
SERVICE_NAME = "Test Haircut"
Role = Literal["ADMIN", "BARBER"]


@dataclass(frozen=True)
class Contact:
    name: str
    phone: str
    email: str


def customer() -> Contact:
    identity = str(uuid4())[:12]
    return Contact(
        name=f"Test Client {identity}",
        phone=f"+38000{randbelow(10_000_000):07}",
        email=f"{identity}@example.test",
    )


def date_offset(days: int) -> date:
    return datetime.now(ZoneInfo(TIMEZONE)).date() + timedelta(days=days)


def monday(week: int) -> date:
    earliest = date_offset(1)
    return earliest + timedelta(days=(-earliest.weekday()) % 7 + week * 7)


def slot_start(day: date, time: str) -> str:
    local = datetime.fromisoformat(f"{day}T{time}").replace(tzinfo=ZoneInfo(TIMEZONE))
    return (
        local.astimezone(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    )


def credentials(role: Role) -> tuple[str, str]:
    email = os.getenv(f"BOOKING_DEMO_{role}_EMAIL")
    password = os.getenv(f"BOOKING_DEMO_{role}_PASSWORD")
    if not email or not password:
        raise ValueError(f"Set the seeded {role} credentials before running UI tests.")
    return email, password
