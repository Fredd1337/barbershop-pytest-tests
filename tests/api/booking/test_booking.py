from flows.api.booking.booking_api_flow import BookingApiFlow
from test_data.booking import (
    BREAK_START,
    CONCURRENT_START,
    LAST_START_BEFORE_BREAK,
    OVERLAPPING_START,
)


def test_q01_03_concurrent_requests_produce_one_booking_and_one_conflict(
    booking_api_flow: BookingApiFlow,
) -> None:
    booking_api_flow.expect_available(CONCURRENT_START)
    booking_api_flow.expect_one_reservation_wins(CONCURRENT_START)
    booking_api_flow.expect_unavailable(CONCURRENT_START)


def test_q01_04_service_may_end_at_closing_but_cannot_cross_a_break(
    booking_api_flow: BookingApiFlow,
) -> None:
    booking_api_flow.expect_break_availability(
        LAST_START_BEFORE_BREAK, OVERLAPPING_START
    )
    booking_api_flow.expect_overlapping_reservation_rejected(OVERLAPPING_START)
    booking_api_flow.expect_reservation_ends_at(LAST_START_BEFORE_BREAK, BREAK_START)


def test_q01_05_rejects_malformed_and_past_booking_dates(
    booking_api_flow: BookingApiFlow,
) -> None:
    booking_api_flow.expect_malformed_date_rejected()
    booking_api_flow.expect_past_date_rejected()
