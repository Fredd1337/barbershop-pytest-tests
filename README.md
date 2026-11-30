# cabinet.74 automation | Python + pytest

[![Checks](https://github.com/Fredd1337/barbershop-pytest-tests/actions/workflows/checks.yml/badge.svg)](https://github.com/Fredd1337/barbershop-pytest-tests/actions/workflows/checks.yml)

A QA automation portfolio covering public appointment booking and staff workflows. The [TypeScript + Playwright suite](https://github.com/Fredd1337/barbershop-playwright-tests) covers the same cases against the same application. This edition uses pytest for execution, Playwright for browser automation, and HTTPX for API checks.

## Start with the code

- [Booking lifecycle and staff access](tests/ui/test_appointment.py) expresses each journey as business actions and assertions. The booking lifecycle checks that moving or canceling an appointment changes the public availability API.
- [Booking Page Object](pages/booking_page.py) and [Staff Page Object](pages/staff_page.py) initialize fixed locators in their constructors and use methods for data-driven locators. [Shared controls](pages/controls.py) select custom dropdown options by stable test IDs and check for horizontal overflow.
- [pytest fixtures](conftest.py) configure fresh browser and API contexts and select the test date for the active profile. [Test data helpers](support/data.py) use the studio’s timezone and generate synthetic contacts.
- [API cases](tests/api/test_booking.py) validate the HTTP contract through the [HTTPX client](support/booking_api.py). The concurrency test submits both requests to separate workers before reading the results.
- The [matrix script](scripts/run-matrix.sh) runs the three profiles with native pytest-playwright flags and writes reports to separate directories.

## Coverage

| Case | What the test verifies | Desktop Chromium | WebKit 393 × 852 | WebKit 440 × 956 |
| --- | --- | :---: | :---: | :---: |
| Q01-01 | Customer books through the public form. Admin finds the appointment in the calendar, reschedules it, and cancels it. Availability releases the correct slot after each change. | ✓ | ✓ | ✓ |
| Q01-02 | Guests are redirected to login. A barber can view their own appointment without customer contacts and receives a 404 for another barber’s appointment. | ✓ | ✓ | ✓ |
| Q01-03 | Two simultaneous requests for one slot yield one confirmation and one conflict. The reserved slot disappears from availability. | ✓ | | |
| Q01-04 | A service can finish at the start of a break. A booking that overlaps that break is rejected. | ✓ | | |
| Q01-05 | Availability rejects malformed dates. Availability and reservation both reject past dates. | ✓ | | |

The API cases run once per suite because they exercise the same server for each browser. Both UI cases check horizontal page overflow. WebKit uses iPhone emulation.

Verified on 30 November 2026 against the production build and PostgreSQL 17. All nine test executions passed across the three profiles.

## Test environment

Use a local test instance of cabinet.74 with a fresh PostgreSQL database and synthetic data. The application repository is private. The public workflow runs static checks and collects tests. End-to-end execution runs in the application’s CI and requires an instance with this seed locally.

- HTTP origin in `E2E_BASE_URL` (default `http://localhost:3100`)
- Credentials in `BOOKING_DEMO_ADMIN_EMAIL`, `BOOKING_DEMO_ADMIN_PASSWORD`, `BOOKING_DEMO_BARBER_EMAIL`, and `BOOKING_DEMO_BARBER_PASSWORD`
- Active location ID 101 in `Europe/Kyiv` and active 45-minute service ID 101 named `Test Haircut`
- Two active barbers at the location. ID 101 is `Test Barber One` and ID 102 is `Test Barber Two`. The BARBER account is linked to ID 101.
- Both barbers work Monday–Friday, 10:00–13:00 and 14:00–18:00, with 15-minute slot steps. Keep external calendars disconnected.

The suite generates synthetic customer data and reserves a different Monday for each browser profile. Start with a fresh database for each full run or rerun. Some API scenarios intentionally leave confirmed appointments, and automatic retries are disabled.

## Run locally

Requirements are Python 3.12+, uv, and the seeded instance described above. Export the URL and credentials in the shell.

```sh
uv sync --locked
uv run --locked playwright install chromium webkit
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
uv run --locked pytest --collect-only -q
bash scripts/run-matrix.sh
```

On a fresh Linux machine, add `--with-deps` to the browser install command. For a targeted run against a fresh database, use `uv run --locked pytest tests/ui --browser webkit --device "iPhone 14 Pro" --mobile-width 393 -k q01_01`.

Each matrix profile writes an HTML report and JUnit XML under `test-results/`. Failed browser tests retain traces and screenshots. Open a trace with `uv run --locked playwright show-trace path/to/trace.zip`.
