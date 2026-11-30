import re
from typing import Literal, cast
from urllib.parse import urlsplit

from playwright.sync_api import Locator, Page, Route, expect

from helpers.ui.ui_checks import expect_no_page_overflow

type Element = list[str]
type PageCheck = tuple[str, str, list[Element]]
type SemanticRole = Literal["button", "heading", "link", "list", "navigation"]


class SitePage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.main = page.get_by_role("main")
        self.review_list = page.get_by_role(
            "list", name="Опубліковані відгуки", exact=True
        )
        self.empty_reviews = page.get_by_text(
            "Опублікованих відгуків поки немає.", exact=True
        )
        self.invitation = page.get_by_label("Посилання для клієнта", exact=True)

    def allow_reads_only(self) -> None:
        def read_only(route: Route) -> None:
            if route.request.method in {"GET", "HEAD", "OPTIONS"}:
                route.continue_()
            else:
                route.abort()

        self.page.route("**/*", read_only)

    def expect_page(self, check: PageCheck, landing: str | None = None) -> None:
        path, title, elements = check
        response = self.page.goto(path)
        assert response is not None and response.status == 200
        destination = re.escape(landing or path)
        expect(self.page).to_have_url(re.compile(rf"^https?://[^/]+{destination}$"))
        expect(
            self.main.get_by_role("heading", name=title, level=1, exact=True)
        ).to_be_visible()

        for kind, name, *targets in elements:
            locator = self._element(kind, name).first
            expect(locator, f"{path} · {name}").to_be_visible()
            if targets:
                href = targets[0]
                expect(locator).to_have_attribute(
                    "href", re.compile(href) if kind == "link-pattern" else href
                )
        expect_no_page_overflow(self.page)

    def expect_reviews(self) -> None:
        if self.review_list.count():
            first = self.review_list.get_by_role("listitem").first
            expect(first.get_by_role("blockquote")).not_to_have_text(
                re.compile(r"^\s*$")
            )
            expect(first.get_by_text(re.compile(r"^[1-5] з 5$"))).to_have_count(1)
        else:
            expect(self.empty_reviews).to_be_visible()

    def invitation_path(self) -> str:
        invitation = urlsplit(self.invitation.input_value())
        page_url = urlsplit(self.page.url)
        assert (invitation.scheme, invitation.netloc) == (
            page_url.scheme,
            page_url.netloc,
        )
        assert re.fullmatch(r"/review/[\w-]+", invitation.path)
        return invitation.path

    def _element(self, kind: str, name: str) -> Locator:
        if kind == "button-prefix":
            return self.main.get_by_role(
                "button", name=re.compile(rf"^{re.escape(name)} ")
            )
        if kind == "testid":
            return self.page.get_by_test_id(name)
        if kind == "label":
            return self.main.get_by_label(name, exact=True)
        if kind == "text":
            return self.main.get_by_text(name, exact=True)
        scope = self.page if kind == "navigation" else self.main
        return scope.get_by_role(
            "link" if kind == "link-pattern" else cast(SemanticRole, kind),
            name=name,
            exact=True,
        )
