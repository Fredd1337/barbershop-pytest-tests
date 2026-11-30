from datetime import date
from typing import Any

import pytest
from playwright.sync_api import Page

from api.booking_api import BookingApi
from flows.ui.booking_lifecycle_flow import BookingLifecycleFlow
from flows.ui.staff_access_flow import StaffAccessFlow
from pages.booking_page import BookingPage
from pages.staff_page import StaffPage
from support.data import TIMEZONE, monday

MOBILE_VIEWPORTS = {393: (852, 1), 440: (956, 2)}


@pytest.fixture(scope="session")
def browser_context_args(
    browser_context_args: dict[str, Any],
    browser_name: str,
    pytestconfig: pytest.Config,
) -> dict[str, Any]:
    args = {
        "viewport": {"width": 1280, "height": 720},
        **browser_context_args,
        "locale": "uk-UA",
        "timezone_id": TIMEZONE,
    }
    width = pytestconfig.getoption("--mobile-width")
    if width is not None:
        if (
            browser_name != "webkit"
            or pytestconfig.getoption("--device") != "iPhone 14 Pro"
        ):
            raise pytest.UsageError(
                "--mobile-width requires WebKit and the iPhone 14 Pro device."
            )
        height, _ = MOBILE_VIEWPORTS[width]
        args["viewport"] = {"width": width, "height": height}
    return args


@pytest.fixture(scope="session")
def base_url(target_url: str) -> str:
    return target_url


@pytest.fixture
def ui_date(pytestconfig: pytest.Config) -> date:
    width = pytestconfig.getoption("--mobile-width")
    week = MOBILE_VIEWPORTS[width][1] if width is not None else 0
    return monday(week)


@pytest.fixture
def booking_lifecycle(
    page: Page, booking_api: BookingApi, ui_date: date
) -> BookingLifecycleFlow:
    return BookingLifecycleFlow(
        page, BookingPage(page), StaffPage(page), booking_api, ui_date
    )


@pytest.fixture
def staff_access(page: Page, booking_api: BookingApi, ui_date: date) -> StaffAccessFlow:
    return StaffAccessFlow(page, StaffPage(page), booking_api, ui_date)
