from flows.ui.booking_lifecycle_flow import BookingLifecycleFlow
from flows.ui.staff_access_flow import StaffAccessFlow


def test_q01_01_customer_books_and_staff_reschedules_and_cancels(
    booking_lifecycle: BookingLifecycleFlow,
) -> None:
    booking_lifecycle.book_and_verify_confirmation()
    booking_lifecycle.open_confirmed_appointment_as_admin()
    booking_lifecycle.reschedule_and_verify_availability()
    booking_lifecycle.cancel_and_verify_slot_released()


def test_q01_02_barber_sees_only_their_appointments_and_no_customer_contacts(
    staff_access: StaffAccessFlow,
) -> None:
    own_id, other_id = staff_access.seed_appointments()

    staff_access.expect_guest_redirect(own_id)
    staff_access.open_calendar_and_verify_barber_scope()
    staff_access.expect_own_appointment_without_contacts(own_id)
    staff_access.expect_other_appointment_denied(other_id)
