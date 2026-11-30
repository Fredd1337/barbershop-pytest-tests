from datetime import date

import pytest

from api_methods.booking.booking_model import BookingModel
from flows.api.booking.booking_api_flow import BookingApiFlow
from helpers.booking.time import monday


@pytest.fixture
def booking_day() -> date:
    return monday(0)


@pytest.fixture
def booking_api_flow(booking_model: BookingModel, booking_day: date) -> BookingApiFlow:
    return BookingApiFlow(booking_model, booking_day)
