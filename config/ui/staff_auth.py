import os

from models.booking import Role


def credentials(role: Role) -> tuple[str, str]:
    email = os.getenv(f"BOOKING_DEMO_{role}_EMAIL")
    password = os.getenv(f"BOOKING_DEMO_{role}_PASSWORD")
    if not email or not password:
        raise ValueError(f"Set the seeded {role} credentials before running UI tests.")
    return email, password
