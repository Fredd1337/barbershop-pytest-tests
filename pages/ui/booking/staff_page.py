import re
from datetime import date

from playwright.sync_api import Locator, Page, Response, expect

from components.ui.select import SelectControl
from config.ui.staff_auth import credentials
from models.booking import Role


class StaffPage:
    def __init__(self, page: Page) -> None:
        self._page = page
        self.calendar_heading = page.get_by_role("heading", name="Календар записів")
        self.start_time = page.get_by_test_id("staff-appointment-start")
        self.status = page.get_by_test_id("staff-appointment-status")
        self._calendar_appointments = page.get_by_test_id("staff-calendar-appointment")
        self._login_email = page.get_by_label("Email")
        self._login_password = page.get_by_label("Пароль")
        self._login_button = page.get_by_role("button", name="Увійти", exact=True)
        self._move_link = page.get_by_role("link", name="Перенести запис")
        self._move_heading = page.get_by_role(
            "heading", name=re.compile("^Перенести запис №")
        )
        self._slot_select = SelectControl(page, "staff-slot")
        self._move_button = page.get_by_role("button", name="Перенести запис")
        self._status_select = SelectControl(page, "staff-status")
        self._apply_status_button = page.get_by_role("button", name="Змінити статус")

    def client_link(self, name: str) -> Locator:
        return self._calendar_appointments.and_(
            self._page.get_by_role("link", name=name)
        )

    def appointment_heading(self, appointment_id: int) -> Locator:
        return self._page.get_by_role(
            "heading", name=f"Запис №{appointment_id}", exact=True
        )

    def client_detail(self, value: str) -> Locator:
        return self._page.get_by_text(value, exact=True)

    def open_calendar(self, day: date) -> None:
        self._page.goto(f"/admin?date={day}")

    def open_appointment(self, appointment_id: int) -> Response | None:
        return self._page.goto(f"/admin/appointments/{appointment_id}")

    def login(self, role: Role) -> None:
        email, password = credentials(role)
        self._page.goto("/admin/login")
        self._login_email.fill(email)
        self._login_password.fill(password)
        self._login_button.click()
        expect(self.calendar_heading).to_be_visible()

    def open_move(self) -> None:
        self._move_link.click()
        self._move_heading.wait_for()

    def move_to(self, starts_at: str) -> None:
        self._slot_select.choose(starts_at)
        self._move_button.click()

    def cancel(self) -> None:
        self._status_select.choose("CANCELLED")
        self._apply_status_button.click()
