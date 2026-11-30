from collections.abc import Iterator

import pytest
from httpx import Client

from api_methods.booking.booking_model import BookingModel
from config.environment import get_target_url


@pytest.fixture(scope="session")
def target_url() -> str:
    return get_target_url()


@pytest.fixture
def booking_model(target_url: str) -> Iterator[BookingModel]:
    with Client(base_url=target_url, timeout=20, trust_env=False) as client:
        yield BookingModel(client)
