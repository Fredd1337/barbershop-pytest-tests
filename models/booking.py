from dataclasses import dataclass
from typing import Literal

Role = Literal["ADMIN", "BARBER"]


@dataclass(frozen=True)
class Contact:
    name: str
    phone: str
    email: str


@dataclass(frozen=True)
class StaffAppointment:
    id: int
    contact: Contact
