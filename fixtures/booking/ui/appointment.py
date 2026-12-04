from datetime import date

import pytest
from playwright.sync_api import Page

from api_methods.booking.booking_model import BookingModel
from config.ui.projects import MOBILE_VIEWPORTS
from flows.ui.booking.booking_lifecycle_flow import BookingLifecycleFlow
from flows.ui.booking.staff_access_flow import StaffAccessFlow
from helpers.booking.time import booking_day_for_attempt
from pages.ui.booking.booking_page import BookingPage
from pages.ui.booking.staff_page import StaffPage


@pytest.fixture
def booking_day(pytestconfig: pytest.Config, booking_retry: int) -> date:
    width = pytestconfig.getoption("--mobile-width")
    week = MOBILE_VIEWPORTS[width][1] if width is not None else 0
    return booking_day_for_attempt(week, booking_retry)


@pytest.fixture
def booking_page(page: Page) -> BookingPage:
    return BookingPage(page)


@pytest.fixture
def staff_page(page: Page) -> StaffPage:
    return StaffPage(page)


@pytest.fixture
def booking_lifecycle(
    page: Page,
    booking_page: BookingPage,
    staff_page: StaffPage,
    booking_model: BookingModel,
    booking_day: date,
) -> BookingLifecycleFlow:
    return BookingLifecycleFlow(
        page, booking_page, staff_page, booking_model, booking_day
    )


@pytest.fixture
def staff_access(
    page: Page, staff_page: StaffPage, booking_day: date
) -> StaffAccessFlow:
    return StaffAccessFlow(page, staff_page, booking_day)
