from flows.api.booking_flow import BookingApiFlow


def test_q01_03_concurrent_requests_produce_one_booking_and_one_conflict(
    booking_api_flow: BookingApiFlow,
) -> None:
    time = "10:00"

    booking_api_flow.expect_available(time)
    booking_api_flow.expect_one_reservation_wins(time)
    booking_api_flow.expect_unavailable(time)


def test_q01_04_service_may_end_at_closing_but_cannot_cross_a_break(
    booking_api_flow: BookingApiFlow,
) -> None:
    last_valid_start = "12:15"
    overlapping_start = "12:30"

    booking_api_flow.expect_break_availability(last_valid_start, overlapping_start)
    booking_api_flow.expect_overlapping_reservation_rejected(overlapping_start)
    booking_api_flow.expect_reservation_ends_at(last_valid_start, "13:00")


def test_q01_05_rejects_malformed_and_past_booking_dates(
    booking_api_flow: BookingApiFlow,
) -> None:
    booking_api_flow.expect_malformed_date_rejected()
    booking_api_flow.expect_past_date_rejected()
