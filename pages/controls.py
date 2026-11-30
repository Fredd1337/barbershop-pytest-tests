import re

from playwright.sync_api import Page


def choose_option(page: Page, label: str, option: str | re.Pattern[str]) -> None:
    page.get_by_role("button", name=re.compile(f"^{re.escape(label)} ")).click()
    page.get_by_role("option", name=option, exact=isinstance(option, str)).click()


def expect_no_page_overflow(page: Page) -> None:
    page.wait_for_function(
        "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth",
        timeout=5_000,
    )
