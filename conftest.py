import os
from collections.abc import Iterator
from datetime import date
from typing import Any
from urllib.parse import urlsplit

import pytest
from httpx import Client
from playwright.sync_api import Page

from pages.booking_page import BookingPage
from pages.staff_page import StaffPage
from support.booking_api import BookingApi
from support.data import TIMEZONE, monday

MOBILE_VIEWPORTS = {393: (852, 1), 440: (956, 2)}


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--mobile-width", type=int, choices=MOBILE_VIEWPORTS)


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
def target_url() -> str:
    target = urlsplit(os.getenv("E2E_BASE_URL", "http://localhost:3100"))
    if (
        target.scheme != "http"
        or target.hostname not in {"localhost", "127.0.0.1"}
        or target.path not in {"", "/"}
        or target.username is not None
        or target.query
        or target.fragment
    ):
        raise ValueError(
            "E2E_BASE_URL must be a local HTTP origin for a disposable test instance."
        )
    return f"{target.scheme}://{target.netloc}"


@pytest.fixture(scope="session")
def base_url(target_url: str) -> str:
    return target_url


@pytest.fixture
def api(target_url: str) -> Iterator[BookingApi]:
    with Client(base_url=target_url, timeout=20, trust_env=False) as client:
        yield BookingApi(client)


@pytest.fixture
def booking(page: Page) -> BookingPage:
    return BookingPage(page)


@pytest.fixture
def staff(page: Page) -> StaffPage:
    return StaffPage(page)


@pytest.fixture
def ui_date(pytestconfig: pytest.Config) -> date:
    width = pytestconfig.getoption("--mobile-width")
    week = MOBILE_VIEWPORTS[width][1] if width is not None else 0
    return monday(week)
