import re
from datetime import date

from playwright.sync_api import Page, expect

from pages.booking_page import BookingPage
from pages.controls import expect_no_page_overflow
from pages.staff_page import StaffPage
from support.booking_api import BookingApi
from support.data import (
    OTHER_ID,
    OWNER_ID,
    OWNER_NAME,
    SERVICE_NAME,
    customer,
    slot_start,
)


def test_q01_01_customer_books_and_staff_reschedules_and_cancels(
    page: Page, booking: BookingPage, staff: StaffPage, api: BookingApi, ui_date: date
) -> None:
    client = customer()
    original = slot_start(ui_date, "15:00")
    moved = slot_start(ui_date, "16:00")

    booking.open_slots(OWNER_NAME, SERVICE_NAME, ui_date)
    expect_no_page_overflow(page)
    booking.confirm("15:00", client)
    expect(booking.confirmation()).to_be_visible()

    staff.login("ADMIN")
    staff.open_calendar(ui_date)
    expect(staff.calendar_heading()).to_be_visible()
    expect_no_page_overflow(page)
    staff.client_link(client.name).click()
    expect(staff.start_time()).to_have_attribute("datetime", original)
    expect(staff.client_detail(client.phone)).to_be_visible()
    expect(staff.client_detail(client.email)).to_be_visible()
    assert original not in api.available_starts(ui_date)

    staff.open_move()
    expect_no_page_overflow(page)
    staff.move_to("16:00")
    expect(staff.start_time()).to_have_attribute("datetime", moved)
    after_move = api.available_starts(ui_date)
    assert original in after_move
    assert moved not in after_move

    staff.cancel()
    expect(staff.status("Скасовано")).to_be_visible()
    assert moved in api.available_starts(ui_date)


def test_q01_02_barber_sees_only_their_appointments_and_no_customer_contacts(
    page: Page, staff: StaffPage, api: BookingApi, ui_date: date
) -> None:
    own_client, other_client = customer(), customer()
    own = api.seed_appointment(ui_date, "14:00", own_client, OWNER_ID)
    other = api.seed_appointment(ui_date, "14:00", other_client, OTHER_ID)

    staff.open_appointment(own)
    expect(page).to_have_url(re.compile(r"/admin/login$"))
    staff.login("BARBER")
    staff.open_calendar(ui_date)
    expect(staff.client_link(own_client.name)).to_be_visible()
    expect(staff.client_link(other_client.name)).to_have_count(0)
    expect_no_page_overflow(page)

    staff.client_link(own_client.name).click()
    expect(staff.appointment_heading(own)).to_be_visible()
    expect(staff.client_detail(own_client.name)).to_be_visible()
    expect(staff.client_detail(own_client.phone)).to_have_count(0)
    expect(staff.client_detail(own_client.email)).to_have_count(0)
    denied = staff.open_appointment(other)
    assert denied is not None and denied.status == 404
    expect(staff.client_detail(other_client.name)).to_have_count(0)
