from datetime import date

from playwright.sync_api import Locator, Page

from components.ui.select import SelectControl
from models.booking import Contact


class BookingPage:
    def __init__(self, page: Page) -> None:
        self._page = page
        self.confirmation = page.get_by_role("heading", name="Запис підтверджено")
        self._barber_select = SelectControl(page, "booking-barber")
        self._service_select = SelectControl(page, "booking-service")
        self._date_value = page.get_by_test_id("booking-date-value")
        self._date_trigger = page.get_by_test_id("booking-date")
        self._next_month = page.get_by_test_id("booking-date-next-month")
        self._find_slots_button = page.get_by_role("button", name="Знайти вільний час")
        self._contact_group = page.get_by_role("group", name="Час і контакти")
        self._name_input = page.get_by_label("Ім’я", exact=True)
        self._phone_input = page.get_by_label("Телефон", exact=True)
        self._email_input = page.get_by_label("Електронна пошта (необов’язково)")
        self._confirm_button = page.get_by_role("button", name="Підтвердити запис")

    def open_slots(self, barber_id: int, service_id: int, day: date) -> None:
        self._page.goto("/booking")
        self._barber_select.choose(barber_id)
        self._service_select.choose(service_id)

        selected = self._date_value.input_value()
        self._date_trigger.click()
        if selected[:7] != day.isoformat()[:7]:
            self._next_month.click()
        self._date_option(day).click()
        self._find_slots_button.click()
        self._contact_group.wait_for()

    def confirm(self, starts_at: str, contact: Contact) -> None:
        self._slot(starts_at).click()
        self._name_input.fill(contact.name)
        self._phone_input.fill(contact.phone[4:])
        self._email_input.fill(contact.email)
        self._confirm_button.click()

    def _date_option(self, day: date) -> Locator:
        return self._page.get_by_test_id(f"booking-date-day-{day}")

    def _slot(self, starts_at: str) -> Locator:
        return self._page.get_by_test_id(f"booking-slot-{starts_at}")
