import os
from typing import Any

import pytest

from fixtures.booking.ui import appointment
from fixtures.smoke.ui import site

staff_page = appointment.staff_page
public_site = site.public_site
staff_site = site.staff_site


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, Any]) -> dict[str, Any]:
    if os.getenv("E2E_PREVIEW") != "1":
        return browser_context_args
    return {
        **browser_context_args,
        "base_url": "https://cabinet74-preview.barbershop-project.workers.dev",
        "service_workers": "block",
    }
