from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

from constants.booking import TIMEZONE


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
