# cabinet.74 automation | Python + pytest

[![Checks](https://github.com/Fredd1337/barbershop-pytest-tests/actions/workflows/checks.yml/badge.svg)](https://github.com/Fredd1337/barbershop-pytest-tests/actions/workflows/checks.yml)

A QA automation portfolio covering public appointment booking and staff workflows. The [TypeScript + Playwright suite](https://github.com/Fredd1337/barbershop-playwright-tests) covers the same cases against the same application. This edition uses pytest for execution, Playwright for browser automation, and HTTPX for API checks.

Explore the application on Cloudflare preview. [Public website](https://cabinet74-preview.barbershop-project.workers.dev/) · [Admin login](https://cabinet74-preview.barbershop-project.workers.dev/admin/login)

## Start with the code

- [Booking UI specs](tests/ui/booking/test_appointment.py) and [booking API specs](tests/api/booking/test_booking.py) read as named flow calls.
- [UI flows](flows/ui/booking) coordinate page actions and assertions. The [API flow](flows/api/booking/booking_api_flow.py) runs HTTP scenarios and prepares appointments through the [booking model](api_methods/booking/booking_model.py).
- [API fixtures](fixtures/booking/api) provide an HTTPX client and the booking flow. [UI fixtures](fixtures/booking/ui) extend that setup through the [scoped pytest conftest](tests/ui/booking/conftest.py) and provide browser pages and UI flows.
- [Page Objects](pages/ui/booking) keep fixed locators in constructors and use reusable [components](components/ui). [Booking helpers](helpers/booking) handle dates, and [UI helpers](helpers/ui) check for overflow. [Constants](constants) identify the seeded catalog, and [test data](test_data) defines scenario values and creates synthetic contacts.
- The [matrix script](scripts/run-matrix.sh) runs the HTTP-only API suite and three [UI profiles](config/ui/projects.py) with native pytest-playwright flags.

## Coverage

### Booking workflows

| Case | What the test verifies | HTTP API | Desktop Chromium | WebKit 393 × 852 | WebKit 440 × 956 |
| --- | --- | :---: | :---: | :---: | :---: |
| Q01-01 | Customer books through the public form. Admin finds the appointment in the calendar, reschedules it, and cancels it. Availability releases the correct slot after each change. | | ✓ | ✓ | ✓ |
| Q01-02 | Guests are redirected to login. A barber can view their own appointment without customer contacts and receives a 404 for another barber’s appointment. | | ✓ | ✓ | ✓ |
| Q01-03 | Two simultaneous requests for one slot yield one confirmation and one conflict. The reserved slot disappears from availability. | ✓ | | | |
| Q01-04 | A service can finish at the start of a break. A booking that overlaps that break is rejected. | ✓ | | | |
| Q01-05 | Availability rejects malformed dates. Availability and reservation both reject past dates. | ✓ | | | |

### UI smoke suite

| Area | What the tests verify | Isolated environment | Hosted preview |
| --- | --- | --- | --- |
| Public website | Home, services, barbers, reviews, and booking render their expected headings, controls, and links. | Chromium and both WebKit sizes | Chromium |
| Staff sign-in and guest access | The login form renders and opening `/admin` as a guest leads to staff sign-in. | Chromium and both WebKit sizes | Chromium |
| Authenticated admin | Calendar, overview, catalog, services, barbers, schedule, gallery, moderation, appointments, and client history render their key controls with synthetic data. | Chromium and both WebKit sizes | |
| Review invitations | The review form renders and the legacy invitation URL redirects to it. | Chromium and both WebKit sizes | |

The suite checks for horizontal page overflow. The full matrix runs **36 test executions** on a disposable database across HTTP API, Chromium, and WebKit at 393 × 852 and 440 × 956. The [hosted preview job](#smoke-test-the-hosted-preview) runs **7 read-only smoke tests** in Chromium.

## Test environment

Use a local test instance of cabinet.74 with a fresh PostgreSQL database and synthetic data. The application repository is private. The public repository runs static checks and public smoke tests on the hosted preview. The application’s CI runs the complete suite on an isolated PostgreSQL database.

- HTTP origin in `E2E_BASE_URL` (default `http://localhost:3100`)
- Credentials in `BOOKING_DEMO_ADMIN_EMAIL`, `BOOKING_DEMO_ADMIN_PASSWORD`, `BOOKING_DEMO_BARBER_EMAIL`, and `BOOKING_DEMO_BARBER_PASSWORD`
- Active location ID 101 in `Europe/Kyiv` and active 45-minute service ID 101 named `Test Haircut`
- Two active barbers at the location. ID 101 is `Test Barber One` and ID 102 is `Test Barber Two`. The BARBER account is linked to ID 101.
- Both barbers work Monday–Friday, 10:00–13:00 and 14:00–18:00, with 15-minute slot steps. Keep external calendars disconnected.

The suite generates synthetic customer data and starts each browser profile on a different Monday. Failed tests can retry twice. Booking fixtures use Tuesday on the first retry and Wednesday on the second, so appointments created by earlier attempts stay outside the new attempt's date. Start with a fresh database for each full run. The cabinet.74 VS Code workspace prepares a fresh disposable database when running its test tasks.

## Smoke test the hosted preview

To run **Browser smoke against Cloudflare preview**, open **Actions → Checks → Run workflow** on `main`. The job checks public pages, the staff login screen, and the guest redirect in Chromium with read-only browser traffic. Reports are attached to the Actions run.

```sh
E2E_PREVIEW=1 uv run --locked pytest tests/ui/smoke/test_public.py --browser chromium
```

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

For API coverage without browser binaries, run `uv run --locked pytest tests/api` after `uv sync --locked`.

On a fresh Linux machine, add `--with-deps` to the browser install command. For a targeted run against a fresh database, use `uv run --locked pytest tests/ui/booking --browser webkit --device "iPhone 14 Pro" --mobile-width 393 -k q01_01`.

Each matrix profile writes an HTML report and JUnit XML under `test-results/`. Failed browser tests retain traces and screenshots. Open a trace with `uv run --locked playwright show-trace path/to/trace.zip`.
