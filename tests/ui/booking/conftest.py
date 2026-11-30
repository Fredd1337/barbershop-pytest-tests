from typing import Any

import pytest

from config.ui.projects import MOBILE_VIEWPORTS
from constants.booking import TIMEZONE
from fixtures.booking.ui import appointment

booking_day = appointment.booking_day
booking_lifecycle = appointment.booking_lifecycle
booking_page = appointment.booking_page
staff_access = appointment.staff_access
staff_page = appointment.staff_page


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
