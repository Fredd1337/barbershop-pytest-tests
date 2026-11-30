from pages.ui.booking.staff_page import StaffPage
from pages.ui.smoke.site_page import SitePage
from test_data.site_smoke import REVIEW_PAGE, STAFF_PAGES


def test_admin_pages_render_controls_for_seeded_studio(
    staff_site: SitePage, staff_page: StaffPage
) -> None:
    staff_page.login("ADMIN")
    for check in STAFF_PAGES:
        staff_site.expect_page(check)


def test_review_form_and_legacy_invitation_render(
    staff_site: SitePage, staff_page: StaffPage
) -> None:
    staff_page.login("ADMIN")
    staff_page.open_appointment(900002)
    invitation = staff_site.invitation_path()
    title, controls = REVIEW_PAGE
    staff_site.expect_page((invitation, title, controls))
    staff_site.expect_page(
        (invitation.replace("/review/", "/review-invite/", 1), title, controls),
        invitation,
    )
