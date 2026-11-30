from datetime import date

import pytest

from api_methods.booking.booking_model import BookingModel
from config.projects import MOBILE_VIEWPORTS
from flows.api.booking.booking_api_flow import BookingApiFlow
from helpers.booking.time import monday


@pytest.fixture
def booking_day(pytestconfig: pytest.Config) -> date:
    width = pytestconfig.getoption("--mobile-width")
    week = MOBILE_VIEWPORTS[width][1] if width is not None else 0
    return monday(week)


@pytest.fixture
def booking_api_flow(booking_model: BookingModel, booking_day: date) -> BookingApiFlow:
    return BookingApiFlow(booking_model, booking_day)
