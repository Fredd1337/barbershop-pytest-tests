from playwright.sync_api import Page


def expect_no_page_overflow(page: Page) -> None:
    page.wait_for_function(
        "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth",
        timeout=5_000,
    )
