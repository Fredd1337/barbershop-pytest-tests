from datetime import date

import pytest

from api_methods.booking.booking_model import BookingModel
from flows.api.booking.booking_api_flow import BookingApiFlow
from helpers.booking.time import booking_day_for_attempt


@pytest.fixture
def booking_retry(request: pytest.FixtureRequest) -> int:
    return int(getattr(request.node, "execution_count", 1)) - 1


@pytest.fixture
def booking_day(booking_retry: int) -> date:
    return booking_day_for_attempt(0, booking_retry)


@pytest.fixture
def booking_api_flow(booking_model: BookingModel, booking_day: date) -> BookingApiFlow:
    return BookingApiFlow(booking_model, booking_day)
