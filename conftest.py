import pytest

from config.ui.projects import MOBILE_VIEWPORTS

pytest.register_assert_rewrite("flows")

pytest_plugins = (
    "fixtures.booking.api.booking_model",
    "fixtures.booking.api.booking_api_flow",
)


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--mobile-width", type=int, choices=MOBILE_VIEWPORTS)
