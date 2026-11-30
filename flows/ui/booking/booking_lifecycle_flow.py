from datetime import date

from playwright.sync_api import Page, expect

from api_methods.booking.booking_model import BookingModel
from constants.booking import OWNER_ID, SERVICE_ID
from helpers.booking.time import slot_start
from helpers.ui.ui_checks import expect_no_page_overflow
from pages.ui.booking.booking_page import BookingPage
from pages.ui.booking.staff_page import StaffPage
from test_data.booking import ORIGINAL_START, RESCHEDULED_START, customer


class BookingLifecycleFlow:
    def __init__(
        self,
        page: Page,
        booking: BookingPage,
        staff: StaffPage,
        api: BookingModel,
        day: date,
    ) -> None:
        self._page = page
        self._booking = booking
        self._staff = staff
        self._api = api
        self._day = day
        self._client = customer()
        self._original = slot_start(day, ORIGINAL_START)
        self._moved = slot_start(day, RESCHEDULED_START)

    def book_appointment(self) -> None:
        self._booking.open_slots(OWNER_ID, SERVICE_ID, self._day)
        expect_no_page_overflow(self._page)
        self._booking.confirm(self._original, self._client)

    def expect_booking_confirmation(self) -> None:
        expect(self._booking.confirmation).to_be_visible()

    def open_appointment_as_admin(self) -> None:
        self._staff.login("ADMIN")
        self._staff.open_calendar(self._day)
        expect(self._staff.calendar_heading).to_be_visible()
        expect_no_page_overflow(self._page)
        self._staff.client_link(self._client.name).click()

    def expect_confirmed_appointment(self) -> None:
        expect(self._staff.start_time).to_have_attribute("datetime", self._original)
        expect(self._staff.client_detail(self._client.phone)).to_be_visible()
        expect(self._staff.client_detail(self._client.email)).to_be_visible()
        assert self._original not in self._api.available_starts(self._day)

    def reschedule_appointment(self) -> None:
        self._staff.open_move()
        expect_no_page_overflow(self._page)
        self._staff.move_to(self._moved)

    def expect_rescheduled_appointment(self) -> None:
        expect(self._staff.start_time).to_have_attribute("datetime", self._moved)
        available = self._api.available_starts(self._day)
        assert self._original in available
        assert self._moved not in available

    def cancel_appointment(self) -> None:
        self._staff.cancel()

    def expect_cancelled_appointment(self) -> None:
        expect(self._staff.status).to_have_text("Скасовано")
        assert self._moved in self._api.available_starts(self._day)
