import re
from datetime import date

from playwright.sync_api import Page, expect

from api.booking_api import BookingApi
from pages.controls import expect_no_page_overflow
from pages.staff_page import StaffPage
from support.data import OTHER_ID, OWNER_ID, customer


class StaffAccessFlow:
    def __init__(
        self, page: Page, staff: StaffPage, api: BookingApi, day: date
    ) -> None:
        self._page = page
        self._staff = staff
        self._api = api
        self._day = day
        self._own_client = customer()
        self._other_client = customer()

    def seed_appointments(self) -> tuple[int, int]:
        own = self._api.seed_appointment(self._day, "14:00", self._own_client, OWNER_ID)
        other = self._api.seed_appointment(
            self._day, "14:00", self._other_client, OTHER_ID
        )
        return own, other

    def expect_guest_redirect(self, appointment_id: int) -> None:
        self._staff.open_appointment(appointment_id)
        expect(self._page).to_have_url(re.compile(r"/admin/login$"))

    def open_calendar_and_verify_barber_scope(self) -> None:
        self._staff.login("BARBER")
        self._staff.open_calendar(self._day)
        expect(self._staff.client_link(self._own_client.name)).to_be_visible()
        expect(self._staff.client_link(self._other_client.name)).to_have_count(0)
        expect_no_page_overflow(self._page)

    def expect_own_appointment_without_contacts(self, appointment_id: int) -> None:
        self._staff.client_link(self._own_client.name).click()
        expect(self._staff.appointment_heading(appointment_id)).to_be_visible()
        expect(self._staff.client_detail(self._own_client.name)).to_be_visible()
        expect(self._staff.client_detail(self._own_client.phone)).to_have_count(0)
        expect(self._staff.client_detail(self._own_client.email)).to_have_count(0)

    def expect_other_appointment_denied(self, appointment_id: int) -> None:
        denied = self._staff.open_appointment(appointment_id)
        assert denied is not None and denied.status == 404
        expect(self._staff.client_detail(self._other_client.name)).to_have_count(0)
