from playwright.sync_api import Page


class SelectControl:
    def __init__(self, page: Page, test_id: str) -> None:
        self._page = page
        self._test_id = test_id
        self._trigger = page.get_by_test_id(test_id)

    def choose(self, value: int | str) -> None:
        self._trigger.click()
        self._page.get_by_test_id(f"{self._test_id}-option-{value}").click()


def expect_no_page_overflow(page: Page) -> None:
    page.wait_for_function(
        "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth",
        timeout=5_000,
    )
