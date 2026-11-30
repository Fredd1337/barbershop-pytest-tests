import os
from collections.abc import Iterator
from urllib.parse import urlsplit

import pytest
from httpx import Client

from api.booking_api import BookingApi
from flows.api.booking_flow import BookingApiFlow
from support.data import monday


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


@pytest.fixture
def booking_api(target_url: str) -> Iterator[BookingApi]:
    with Client(base_url=target_url, timeout=20, trust_env=False) as client:
        yield BookingApi(client)


@pytest.fixture
def booking_api_flow(booking_api: BookingApi) -> BookingApiFlow:
    return BookingApiFlow(booking_api, monday(0))
