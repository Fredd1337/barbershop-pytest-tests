import os
from urllib.parse import urlsplit

from models.booking import Role


def get_target_url() -> str:
    target = urlsplit(os.getenv("E2E_BASE_URL", "http://localhost:3100"))
    if (
        target.scheme != "http"
        or target.hostname not in {"localhost", "127.0.0.1"}
        or target.path not in {"", "/"}
        or target.username is not None
        or target.query
        or target.fragment
    ):
        raise ValueError(
            "E2E_BASE_URL must be a local HTTP origin for a disposable test instance."
        )
    return f"{target.scheme}://{target.netloc}"


def credentials(role: Role) -> tuple[str, str]:
    email = os.getenv(f"BOOKING_DEMO_{role}_EMAIL")
    password = os.getenv(f"BOOKING_DEMO_{role}_PASSWORD")
    if not email or not password:
        raise ValueError(f"Set the seeded {role} credentials before running UI tests.")
    return email, password
