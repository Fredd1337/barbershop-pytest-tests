from secrets import randbelow
from uuid import uuid4

from models.booking import Contact

CONCURRENT_START = "10:00"
LAST_START_BEFORE_BREAK = "12:15"
OVERLAPPING_START = "12:30"
BREAK_START = "13:00"
ACCESS_CHECK_START = "14:00"
ORIGINAL_START = "15:00"
RESCHEDULED_START = "16:00"


def customer() -> Contact:
    identity = str(uuid4())[:12]
    return Contact(
        name=f"Test Client {identity}",
        phone=f"+38000{randbelow(10_000_000):07}",
        email=f"{identity}@example.test",
    )
