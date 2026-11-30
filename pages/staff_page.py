import re
from datetime import date

from playwright.sync_api import Locator, Page, Response, expect

from pages.controls import choose_option
from support.data import Role, credentials


class StaffPage:
    def __init__(self, page: Page) -> None:
        self.page = page

    def calendar_heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Календар записів")

    def client_link(self, name: str) -> Locator:
        return self.page.get_by_role("link", name=re.compile(re.escape(name)))

    def appointment_heading(self, appointment_id: int) -> Locator:
        return self.page.get_by_role(
            "heading", name=f"Запис №{appointment_id}", exact=True
        )

    def start_time(self) -> Locator:
        return self.page.locator("main time")

    def status(self, label: str) -> Locator:
        return self.page.locator("main dd").get_by_text(label, exact=True)

    def client_detail(self, value: str) -> Locator:
        return self.page.get_by_text(value, exact=True)

    def open_calendar(self, day: date) -> None:
        self.page.goto(f"/admin?date={day}")

    def open_appointment(self, appointment_id: int) -> Response | None:
        return self.page.goto(f"/admin/appointments/{appointment_id}")

    def login(self, role: Role) -> None:
        email, password = credentials(role)
        self.page.goto("/admin/login")
        self.page.get_by_label("Email").fill(email)
        self.page.get_by_label("Пароль").fill(password)
        self.page.get_by_role("button", name="Увійти", exact=True).click()
        expect(self.calendar_heading()).to_be_visible()

    def open_move(self) -> None:
        self.page.get_by_role("link", name="Перенести запис").click()
        self.page.get_by_role(
            "heading", name=re.compile("^Перенести запис №")
        ).wait_for()

    def move_to(self, time: str) -> None:
        choose_option(self.page, "Час", re.compile(f"^{re.escape(time)} "))
        self.page.get_by_role("button", name="Перенести запис").click()

    def cancel(self) -> None:
        choose_option(self.page, "Новий статус", "Скасовано")
        self.page.get_by_role("button", name="Змінити статус").click()
