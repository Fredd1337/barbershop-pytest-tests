import re
from datetime import date

from playwright.sync_api import Page, expect

from helpers.common.ui_checks import expect_no_page_overflow
from models.booking import StaffAppointment
from pages.booking.staff_page import StaffPage


class StaffAccessFlow:
    def __init__(self, page: Page, staff: StaffPage, day: date) -> None:
        self._page = page
        self._staff = staff
        self._day = day

    def expect_guest_redirect(self, appointment_id: int) -> None:
        self._staff.open_appointment(appointment_id)
        expect(self._page).to_have_url(re.compile(r"/admin/login$"))

    def open_calendar_and_verify_barber_scope(
        self, own: StaffAppointment, other: StaffAppointment
    ) -> None:
        self._staff.login("BARBER")
        self._staff.open_calendar(self._day)
        expect(self._staff.client_link(own.contact.name)).to_be_visible()
        expect(self._staff.client_link(other.contact.name)).to_have_count(0)
        expect_no_page_overflow(self._page)

    def expect_own_appointment_without_contacts(self, own: StaffAppointment) -> None:
        self._staff.client_link(own.contact.name).click()
        expect(self._staff.appointment_heading(own.id)).to_be_visible()
        expect(self._staff.client_detail(own.contact.name)).to_be_visible()
        expect(self._staff.client_detail(own.contact.phone)).to_have_count(0)
        expect(self._staff.client_detail(own.contact.email)).to_have_count(0)

    def expect_other_appointment_denied(self, other: StaffAppointment) -> None:
        denied = self._staff.open_appointment(other.id)
        assert denied is not None and denied.status == 404
        expect(self._staff.client_detail(other.contact.name)).to_have_count(0)
