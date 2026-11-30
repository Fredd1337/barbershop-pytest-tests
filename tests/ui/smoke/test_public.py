import pytest

from pages.ui.smoke.site_page import PageCheck, SitePage
from test_data.site_smoke import PUBLIC_PAGES


@pytest.mark.parametrize("check", PUBLIC_PAGES, ids=[p[0] for p in PUBLIC_PAGES])
def test_public_page_renders_main_controls(
    public_site: SitePage, check: PageCheck
) -> None:
    public_site.expect_page(check)
    if check[0] == "/reviews":
        public_site.expect_reviews()


def test_guest_is_redirected_to_staff_login(public_site: SitePage) -> None:
    public_site.expect_page(
        ("/admin", "Вхід в адмінку", [["button", "Увійти"]]), "/admin/login"
    )
