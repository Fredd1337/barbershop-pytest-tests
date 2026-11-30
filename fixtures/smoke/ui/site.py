import os

import pytest
from playwright.sync_api import Page

from pages.ui.smoke.site_page import SitePage


@pytest.fixture
def public_site(page: Page) -> SitePage:
    site = SitePage(page)
    site.allow_reads_only()
    return site


@pytest.fixture
def staff_site(page: Page) -> SitePage:
    if os.getenv("E2E_PREVIEW") == "1":
        raise pytest.UsageError(
            "Staff smoke tests require a disposable local database."
        )
    return SitePage(page)
