from flows.api.booking.booking_api_flow import BookingApiFlow
from flows.ui.booking.booking_lifecycle_flow import BookingLifecycleFlow
from flows.ui.booking.staff_access_flow import StaffAccessFlow


def test_q01_01_customer_books_and_staff_reschedules_and_cancels(
    booking_lifecycle: BookingLifecycleFlow,
) -> None:
    booking_lifecycle.book_appointment()
    booking_lifecycle.expect_booking_confirmation()
    booking_lifecycle.open_appointment_as_admin()
    booking_lifecycle.expect_confirmed_appointment()
    booking_lifecycle.reschedule_appointment()
    booking_lifecycle.expect_rescheduled_appointment()
    booking_lifecycle.cancel_appointment()
    booking_lifecycle.expect_cancelled_appointment()


def test_q01_02_barber_sees_only_their_appointments_and_no_customer_contacts(
    booking_api_flow: BookingApiFlow,
    staff_access: StaffAccessFlow,
) -> None:
    own, other = booking_api_flow.seed_staff_appointments()

    staff_access.expect_guest_redirect(own.id)
    staff_access.open_calendar_and_verify_barber_scope(own, other)
    staff_access.expect_own_appointment_without_contacts(own)
    staff_access.expect_other_appointment_denied(other)
