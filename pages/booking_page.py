import re
from datetime import date

from playwright.sync_api import Locator, Page

from pages.controls import choose_option
from support.data import Contact


class BookingPage:
    def __init__(self, page: Page) -> None:
        self.page = page

    def confirmation(self) -> Locator:
        return self.page.get_by_role("heading", name="Запис підтверджено")

    def open_slots(self, barber: str, service: str, day: date) -> None:
        self.page.goto("/booking")
        choose_option(self.page, "Майстер", barber)
        choose_option(self.page, "Послуга", service)
        selected = self.page.locator('input[name="date"]').input_value()
        self.page.get_by_role("button", name=re.compile("^Дата ")).click()
        if selected[:7] != str(day)[:7]:
            self.page.get_by_role("button", name="Наступний місяць").click()
        label = self.page.evaluate(
            """(iso) => new Intl.DateTimeFormat("uk-UA", {
                dateStyle: "full", timeZone: "UTC"
            }).format(new Date(iso))""",
            str(day),
        )
        self.page.get_by_role("button", name=label, exact=True).click()
        self.page.get_by_role("button", name="Знайти вільний час").click()
        self.page.get_by_role("group", name="Час і контакти").wait_for()

    def confirm(self, time: str, contact: Contact) -> None:
        self.page.get_by_text(time, exact=True).click()
        self.page.get_by_label("Ім’я", exact=True).fill(contact.name)
        self.page.get_by_label("Телефон", exact=True).fill(contact.phone[4:])
        self.page.get_by_label("Електронна пошта (необов’язково)").fill(contact.email)
        self.page.get_by_role("button", name="Підтвердити запис").click()
