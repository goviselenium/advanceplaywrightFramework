# Advance Playwright Framework — User Guide (Python)

A practical guide for testers and developers using the **Playwright Python** version of AdvancePlaywrightFramework1x.

This framework automates:

- **TTACart UI** — a SauceDemo-style storefront at The Testing Academy
- **Restful Booker API** — a public REST API for booking CRUD exercises

The stack is **pytest + pytest-playwright + Page Object Model + fixtures**.

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Installation](#2-installation)
3. [Project Structure](#3-project-structure)
4. [Configuration](#4-configuration)
5. [Running Tests](#5-running-tests)
6. [Understanding Test Types](#6-understanding-test-types)
7. [Writing UI Tests](#7-writing-ui-tests)
8. [Writing API Tests](#8-writing-api-tests)
9. [Page Object Model](#9-page-object-model)
10. [Fixtures](#10-fixtures)
11. [Test Data](#11-test-data)
12. [Logging](#12-logging)
13. [Reporting](#13-reporting)
14. [Tags and Markers](#14-tags-and-markers)
15. [Quality Checks](#15-quality-checks)
16. [CI/CD](#16-cicd)
17. [Troubleshooting](#17-troubleshooting)
18. [Quick Reference](#18-quick-reference)

---

## 1. Prerequisites

| Requirement | Version |
|-------------|---------|
| Python | 3.11 or higher |
| pip | Latest recommended |
| Git | Any recent version |
| OS | Linux, macOS, or Windows |

You also need network access to:

- `https://app.thetestingacademy.com` (TTACart UI)
- `https://restful-booker.herokuapp.com` (API tests)

---

## 2. Installation

### Step 1 — Clone the repository

```bash
git clone <your-repo-url>
cd advanceplaywrightFramework
```

### Step 2 — Create a virtual environment (recommended)

```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

### Step 3 — Install Python dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Install Playwright browsers

```bash
playwright install --with-deps chromium
```

Install additional browsers if needed:

```bash
playwright install firefox webkit
```

### Step 5 — Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` with your TTACart credentials (defaults are provided for the demo app):

```env
STANDARD_USER=standard_user
TTA_SECRET=tta_secret
```

### Step 6 — Verify the setup

```bash
pytest -m api -q     # Fast check — API tests only
pytest -q            # Full suite (19 tests)
```

Expected result: **19 passed**.

---

## 3. Project Structure

```
advanceplaywrightFramework/
├── conftest.py                 # Global pytest + Playwright fixtures
├── pyproject.toml              # pytest, ruff, mypy configuration
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variable template
│
├── src/
│   ├── api/                    # API service clients
│   │   └── booking_api.py      # Restful Booker client
│   │
│   ├── config/                 # Environment and credentials
│   │   ├── env.py              # Base URL resolution
│   │   └── credentials.py      # Login credentials from .env
│   │
│   ├── pages/                  # Page Object Model (UI)
│   │   ├── base_page.py
│   │   ├── login_page.py
│   │   ├── inventory_page.py
│   │   └── ...
│   │
│   ├── testdata/               # Data factories and JSON schemas
│   │   ├── booking_data.py
│   │   └── schemas/
│   │
│   ├── tests/                  # Test specifications
│   │   ├── e2e/                # TTACart UI tests
│   │   └── api_tests/          # Restful Booker API layers 1–5
│   │
│   └── utils/                  # Shared helpers
│       ├── api_helper.py       # HTTP wrapper
│       ├── element_locator.py  # Locator actions + logging
│       ├── data_generator.py   # Faker-based test data
│       ├── logger.py           # Scoped logging
│       ├── schema_validator.py # JSON Schema validation
│       ├── visual_step.py      # Step screenshots for reports
│       └── custom_reporter.py  # TTA HTML reporter plugin
│
├── logs/                       # Runtime logs (gitignored)
├── tta-report/                 # Custom HTML reports (gitignored)
└── test-results/               # JSON results (gitignored)
```

---

## 4. Configuration

Environment variables are loaded automatically from `.env` via `python-dotenv`.

### TTACart credentials

| Variable | Purpose | Default |
|----------|---------|---------|
| `STANDARD_USER` | Login username | `standard_user` |
| `TTA_SECRET` | Login password | `tta_secret` |

### Environment / URLs

| Variable | Purpose | Default |
|----------|---------|---------|
| `TTA_ENV` | Target environment (`qa`, `stg`, `prod`, `dev`, `api`) | `qa` |
| `BASE_URL` | Overrides all UI base URLs when set | — |
| `QA_BASE_URL` | QA UI URL | `https://app.thetestingacademy.com` |
| `STG_BASE_URL` | Staging UI URL | `https://stage.thetestingacademy.com` |
| `PROD_BASE_URL` | Production UI URL | `https://app.thetestingacademy.com` |
| `API_BASE_URL` | Restful Booker API URL | `https://restful-booker.herokuapp.com` |
| `LOG_LEVEL` | Log verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`) | `INFO` |
| `HEADED` | Set to `1` to run browser in headed mode | headless |

### How base URL resolution works

Defined in `src/config/env.py`:

1. If `BASE_URL` is set → use it everywhere for UI tests.
2. Otherwise, read `TTA_ENV` and pick the matching URL.
3. API tests always use `API_BASE_URL` via the `api_request` fixture.

### Using credentials in tests

```python
from config.credentials import credentials

login_page.login_as(credentials["standard_user"], credentials["password"])
```

---

## 5. Running Tests

### Run everything

```bash
pytest
```

### Run by category

| Command | What it runs |
|---------|--------------|
| `pytest -m api` | API tests only (no browser UI) |
| `pytest -m ui` | UI tests only |
| `pytest -m p0` | Priority 0 tests |
| `pytest -m e2e` | End-to-end tagged tests |
| `pytest -m regression` | Regression-tagged tests |
| `pytest -m "p0 and api"` | Combined marker filter |

### Run a single file or test

```bash
pytest src/tests/e2e/test_e2e_checkout.py
pytest src/tests/e2e/test_e2e_checkout.py::TestCheckout::test_should_complete_checkout_successfully
```

### Browser options

```bash
pytest --headed                  # Visible browser
pytest --browser firefox         # Use Firefox
pytest --browser webkit          # Use WebKit
HEADED=1 pytest -m ui          # Headed via env var
```

### Debug options

```bash
pytest --slowmo 500              # Slow down actions (ms)
pytest -s                        # Show print/log output in console
pytest --tb=long                 # Verbose traceback on failure
```

---

## 6. Understanding Test Types

The framework contains **19 tests** across two domains.

### UI tests (`src/tests/e2e/`)

| File | Description |
|------|-------------|
| `test_e2e_checkout.py` | Full TTACart checkout flow |

Markers: `@pytest.mark.ui`, `@pytest.mark.p0`, `@pytest.mark.e2e`

### API tests (`src/tests/api_tests/`)

Organized in **5 progressive layers** — from raw HTTP calls to full client + schema validation:

| Layer | Folder | What you learn |
|-------|--------|----------------|
| 1 — Raw | `01_restfulbooker_raw/` | Direct Playwright `api_request` calls |
| 2 — Helper | `02_restfulbooker_api_helper/` | Reusable `ApiHelper` wrapper |
| 3 — Client | `03_restfulbooker_fixture_e2e/` | `BookingApi` + pytest fixtures |
| 4 — JSONPath | `04_jsonpath_plus/` | Querying JSON responses |
| 5 — Schema | `05_ajv_schema/` | JSON Schema contract validation |

Markers: `@pytest.mark.api`

---

## 7. Writing UI Tests

### Rules

1. **Use Page Objects** — no raw selectors in test files.
2. **Use fixtures** — inject page objects via `conftest.py`.
3. **Add markers** — every test needs at least one priority/tag marker.
4. **Use the logger** — never use `print()`.

### Example — minimal UI test

```python
import pytest
from config.credentials import credentials


@pytest.mark.ui
@pytest.mark.p0
def test_inventory_shows_products(login_page, inventory_page) -> None:
    login_page.open()
    login_page.login_as(credentials["standard_user"], credentials["password"])
    inventory_page.assert_loaded()
    names = inventory_page.product_names()
    assert len(names) > 0
```

### Example — checkout flow with visual steps

See `src/tests/e2e/test_e2e_checkout.py` for the canonical pattern:

```python
from utils.visual_step import reset_step_counter, visual_step

def test_checkout(page, inventory_page, request) -> None:
    test_id = request.node.nodeid
    reset_step_counter(test_id)

    def step_add_item() -> None:
        inventory_page.add_to_cart("test-allthethings-tshirt-red")

    visual_step(page, "Add one item to the cart", step_add_item, test_id)
```

`visual_step` captures a screenshot at the end of each step and attaches it to the Allure report.

### UI test checklist

- [ ] Markers added (`@pytest.mark.ui`, `@pytest.mark.p0`, etc.)
- [ ] Page objects used (no `page.locator(...)` in the spec)
- [ ] Logger used instead of `print`
- [ ] `mypy src && ruff check src` passes after changes

---

## 8. Writing API Tests

### Raw API call (Layer 1)

Use the `api_request` fixture (not `request` — that name is reserved by pytest):

```python
import pytest
from config.env import api_base_url


@pytest.mark.api
@pytest.mark.p0
def test_ping(api_request) -> None:
    response = api_request.get(f"{api_base_url()}/ping")
    assert response.status == 201
```

### ApiHelper (Layer 2)

```python
from utils.api_helper import ApiHelper


@pytest.mark.api
def test_create_booking(api_request) -> None:
    api = ApiHelper(api_request)
    response = api.post(
        "https://restful-booker.herokuapp.com/booking",
        {"firstname": "Jim", "lastname": "Brown", ...},
    )
    assert api.is_success(response)
    body = api.parse_json_response(response)
    assert body["bookingid"] > 0
```

### BookingApi + fixtures (Layer 3)

```python
import pytest
from testdata.booking_data import build_booking


@pytest.mark.api
@pytest.mark.p0
def test_create_and_delete(booking_api, booker_token) -> None:
    result = booking_api.create_booking(build_booking())
    booking_id = result["bookingid"]

    status = booking_api.delete_booking(booking_id, booker_token)
    assert status == 201
```

### Serial tests (shared state across tests)

Use `pytest-order` markers when tests depend on each other:

```python
@pytest.mark.api
@pytest.mark.serial
@pytest.mark.order(1)
def test_create(booking_api) -> None:
    ...

@pytest.mark.api
@pytest.mark.serial
@pytest.mark.order(2)
def test_update(booking_api, booker_token) -> None:
    ...
```

### JSON Schema validation (Layer 5)

```python
from utils.schema_validator import validate_schema

result = validate_schema(schema_dict, response_body)
assert result.valid, result.error_text
```

---

## 9. Page Object Model

Every UI screen has a class under `src/pages/`. All page objects extend `BasePage`.

### BasePage provides

| Member | Purpose |
|--------|---------|
| `self.page` | Playwright `Page` instance |
| `self.el` | `UtilElementLocator` for actions |
| `self.log` | Scoped logger |
| `self.goto(path)` | Navigate relative to `base_url` |

### Anatomy of a page object

```python
from playwright.sync_api import Locator, Page, expect
from pages.base_page import BasePage


class InventoryPage(BasePage):
    PATH = "/playwright/ttacart/inventory"

    def __init__(self, page: Page) -> None:
        super().__init__(page, "InventoryPage")
        self._title = page.locator('[data-test="title"]')
        self._items = page.locator('[data-test="inventory-item"]')

    def open(self) -> None:
        self.goto(InventoryPage.PATH)
        self.assert_loaded()

    def assert_loaded(self) -> None:
        expect(self._title).to_have_text("Products")

    def add_to_cart(self, item_id: str) -> None:
        self.el.click(self.page.locator(f'[data-test="add-to-cart-{item_id}"]'))
```

### Design rules

1. **Locators are private** (`self._title`) — tests call intent methods (`add_to_cart`).
2. **Use `data-test` attributes** — `[data-test="username"]` is the standard selector style.
3. **One `PATH` constant per page** — keeps navigation DRY.
4. **No assertions in tests for UI details** — page objects expose `assert_loaded()`, `assert_order_complete()`, etc.

### Available page objects

| Class | Screen |
|-------|--------|
| `LoginPage` | Login form |
| `InventoryPage` | Product listing |
| `ItemDetailPage` | Single product view |
| `CartPage` | Shopping cart |
| `CheckoutStepOnePage` | Guest details form |
| `CheckoutStepTwoPage` | Order overview |
| `CheckoutCompletePage` | Order confirmation |

---

## 10. Fixtures

All fixtures live in the root `conftest.py`.

### UI fixtures (page objects)

Inject any page object by adding it as a test parameter:

```python
def test_example(login_page, inventory_page, cart_page) -> None:
    ...
```

| Fixture | Returns |
|---------|---------|
| `login_page` | `LoginPage` |
| `inventory_page` | `InventoryPage` |
| `item_detail_page` | `ItemDetailPage` |
| `cart_page` | `CartPage` |
| `checkout_step_one_page` | `CheckoutStepOnePage` |
| `checkout_step_two_page` | `CheckoutStepTwoPage` |
| `checkout_complete_page` | `CheckoutCompletePage` |
| `page` | Raw Playwright `Page` (from pytest-playwright) |

Fixtures hand over **constructed** page objects, not opened ones. Each test decides when to call `.open()` or navigate.

### API fixtures

| Fixture | Returns |
|---------|---------|
| `api_request` | `APIRequestContext` pointed at Restful Booker |
| `booking_api` | `BookingApi` client instance |
| `booker_token` | Pre-authenticated admin token string |

### Adding a new fixture

1. Create the page object or client class in `src/pages/` or `src/api/`.
2. Add a fixture in `conftest.py`:

```python
@pytest.fixture
def my_new_page(page: Page) -> MyNewPage:
    return MyNewPage(page)
```

3. Use it in tests: `def test_foo(my_new_page): ...`

---

## 11. Test Data

### Faker — UI checkout data

```python
from utils.data_generator import DataGenerator

customer = DataGenerator.checkout_customer()
# customer.firstName, customer.lastName, customer.postalCode

creds = DataGenerator.credentials()
profile = DataGenerator.user_profile()
```

### Faker — API booking payloads

```python
from testdata.booking_data import build_booking

payload = build_booking()                              # random
payload = build_booking({"firstname": "Custom"})       # with overrides
```

### JSON Schema files

Stored in `src/testdata/schemas/`. Used by Layer 5 API tests for contract validation.

---

## 12. Logging

### Root logger

```python
from utils.logger import logger

logger.info("Framework-level message")
```

### Scoped logger (recommended)

```python
from utils.logger import create_logger

log = create_logger("MyTest")
log.info("Step 1: creating booking")
log.debug("Payload details...")
```

Output format:

```
2026-07-06 08:34:52 [INFO] [MyTest] Step 1: creating booking
```

Logs are written to:

- **Console** — during test runs
- **`logs/combined.log`** — persistent file for CI artifacts

Control verbosity with `LOG_LEVEL=DEBUG` in `.env`.

---

## 13. Reporting

### TTA Custom HTML Report

Generated automatically after every run:

```
tta-report/report_YYYYMMDD_HHMMSS.html
```

Open in any browser. Shows pass/fail/skip counts and per-test details.

### JSON results

```
test-results/results.json
```

Machine-readable summary for CI pipelines.

### Allure reports

```bash
pytest --alluredir=allure-results
allure serve allure-results
```

Allure steps are used in API tests via `allure.step(...)`. UI tests use `visual_step` which attaches PNG screenshots.

### Playwright traces

Traces are captured on retry by pytest-playwright defaults. Inspect with:

```bash
playwright show-trace path/to/trace.zip
```

---

## 14. Tags and Markers

Every test must carry at least one marker.

### Available markers

| Marker | Purpose |
|--------|---------|
| `@pytest.mark.p0` | Highest priority |
| `@pytest.mark.p1` | Second priority |
| `@pytest.mark.e2e` | End-to-end flow |
| `@pytest.mark.smoke` | Smoke test |
| `@pytest.mark.lor` | LOR-tagged tests |
| `@pytest.mark.api` | API test (no browser UI) |
| `@pytest.mark.ui` | UI test (requires browser) |
| `@pytest.mark.regression` | Regression suite |
| `@pytest.mark.serial` | Must run in order (with `@pytest.mark.order`) |

### Examples

```python
@pytest.mark.ui
@pytest.mark.p0
@pytest.mark.e2e
def test_checkout(...) -> None:
    ...

@pytest.mark.api
@pytest.mark.p0
@pytest.mark.regression
def test_create_booking(...) -> None:
    ...
```

### Filtering

```bash
pytest -m p0
pytest -m "api and p0"
pytest -m "ui or e2e"
pytest -m "not regression"
```

---

## 15. Quality Checks

**Required after any change under `src/tests/`:**

```bash
mypy src
ruff check src
```

Both must exit with code 0.

### Auto-format

```bash
ruff format src
```

### What gets checked

| Tool | Checks |
|------|--------|
| `mypy` | Type errors in `src/api`, `src/config`, `src/pages`, `src/utils` |
| `ruff` | Lint errors (imports, unused vars, line length) |

---

## 16. CI/CD

GitHub Actions workflow: `.github/workflows/playwright.yml`

On every push/PR to `main`:

1. Install Python 3.12 + pip dependencies
2. Install Playwright Chromium
3. Run `pytest`
4. Upload `playwright-report/`, `tta-report/`, `test-results/` as artifacts

To mirror CI locally:

```bash
pip install -r requirements.txt
playwright install --with-deps chromium
STANDARD_USER=standard_user TTA_SECRET=tta_secret pytest
```

---

## 17. Troubleshooting

### `playwright: command not found`

```bash
pip install playwright
# or ensure your venv bin is on PATH
export PATH="$HOME/.local/bin:$PATH"
playwright install chromium
```

### UI test fails at login

- Check `.env` has valid `STANDARD_USER` and `TTA_SECRET`.
- Verify network access to `https://app.thetestingacademy.com`.
- Run headed to watch: `pytest -m ui --headed`.

### `net::ERR_ABORTED` on navigation

Usually caused by navigating before a prior redirect finishes. The framework handles this by:

- Waiting for the inventory URL after login in `LoginPage.login_as()`
- Using `assert_loaded()` instead of re-navigating after login

### API test returns unexpected status

- Confirm `API_BASE_URL` is reachable: `curl https://restful-booker.herokuapp.com/ping`
- Restful Booker is a shared public API — occasional rate limits or downtime can occur.

### `fixture 'booker_token' not found`

Ensure you are running from the project root where `conftest.py` lives. Fixtures are not discovered if you run pytest from a subdirectory without the root config.

### `request` fixture conflicts

Do **not** name your fixture `request` — pytest reserves that name. Use `api_request` for Playwright API calls.

### Import errors (`ModuleNotFoundError: No module named 'pages'`)

Run pytest from the project root. The `pythonpath = ["src"]` setting in `pyproject.toml` handles imports.

### Tests pass locally but fail in CI

- CI uses headless Chromium — check for timing issues.
- Ensure credentials are set in CI secrets or use the demo defaults.
- Check CI logs in `logs/combined.log` artifact if uploaded.

---

## 18. Quick Reference

### Most-used commands

```bash
# Setup
pip install -r requirements.txt && playwright install --with-deps chromium

# Run
pytest                          # All 19 tests
pytest -m api                   # API only
pytest -m ui --headed           # UI with visible browser
pytest -m p0                    # Priority 0

# Quality
mypy src && ruff check src

# Reports
open tta-report/report_*.html   # macOS
xdg-open tta-report/report_*.html  # Linux
```

### Key files to know

| File | When to edit |
|------|--------------|
| `conftest.py` | Add fixtures, change browser/API config |
| `src/config/env.py` | Add new environment URLs |
| `src/pages/*.py` | Add or update UI interactions |
| `src/api/booking_api.py` | Add API endpoints |
| `src/tests/**` | Write new tests |
| `pyproject.toml` | Add pytest markers, change defaults |
| `.env` | Local credentials and URLs |

### Test count

| Suite | Tests |
|-------|-------|
| UI e2e | 1 |
| API (all layers) | 18 |
| **Total** | **19** |

---

## Further Reading

- [Playwright Python docs](https://playwright.dev/python/docs/intro)
- [pytest documentation](https://docs.pytest.org/)
- [pytest-playwright plugin](https://pytest-playwright.readthedocs.io/)
- [Project README](../README.md)
- [Architecture notes](./architecture.md)
- [Agent/contributor rules](../rules/test-quality-checks.md)

---

*Advance Playwright Framework 1.x — Python edition*
*The Testing Academy — https://thetestingacademy.com*
