from datetime import date

from playwright.sync_api import Page, expect

from api.booking_api import BookingApi
from pages.booking_page import BookingPage
from pages.controls import expect_no_page_overflow
from pages.staff_page import StaffPage
from support.data import OWNER_ID, SERVICE_ID, customer, slot_start


class BookingLifecycleFlow:
    def __init__(
        self,
        page: Page,
        booking: BookingPage,
        staff: StaffPage,
        api: BookingApi,
        day: date,
    ) -> None:
        self._page = page
        self._booking = booking
        self._staff = staff
        self._api = api
        self._day = day
        self._client = customer()
        self._original = slot_start(day, "15:00")
        self._moved = slot_start(day, "16:00")

    def book_and_verify_confirmation(self) -> None:
        self._booking.open_slots(OWNER_ID, SERVICE_ID, self._day)
        expect_no_page_overflow(self._page)
        self._booking.confirm(self._original, self._client)
        expect(self._booking.confirmation).to_be_visible()

    def open_confirmed_appointment_as_admin(self) -> None:
        self._staff.login("ADMIN")
        self._staff.open_calendar(self._day)
        expect(self._staff.calendar_heading).to_be_visible()
        expect_no_page_overflow(self._page)
        self._staff.client_link(self._client.name).click()
        expect(self._staff.start_time).to_have_attribute("datetime", self._original)
        expect(self._staff.client_detail(self._client.phone)).to_be_visible()
        expect(self._staff.client_detail(self._client.email)).to_be_visible()
        assert self._original not in self._api.available_starts(self._day)

    def reschedule_and_verify_availability(self) -> None:
        self._staff.open_move()
        expect_no_page_overflow(self._page)
        self._staff.move_to(self._moved)
        expect(self._staff.start_time).to_have_attribute("datetime", self._moved)
        available = self._api.available_starts(self._day)
        assert self._original in available
        assert self._moved not in available

    def cancel_and_verify_slot_released(self) -> None:
        self._staff.cancel()
        expect(self._staff.status).to_have_text("Скасовано")
        assert self._moved in self._api.available_starts(self._day)
