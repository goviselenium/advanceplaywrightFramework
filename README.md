# Advance Playwright Framework (1.x)

> Production-grade Playwright + Python automation framework built by
[![Playwright](https://img.shields.io/badge/Playwright-1.60-2EAD33?logo=playwright&logoColor=white)](https://playwright.dev)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![pytest](https://img.shields.io/badge/pytest-8.x-0A9EDC?logo=pytest&logoColor=white)](https://docs.pytest.org)

A complete, opinionated Playwright Python framework with **Page Object Model**, **pytest fixtures**, **multi-env config**, **structured logging**, a **custom HTML reporter**, **Allure**, and **CI-ready scripts**.

---

## Features

- **pytest + pytest-playwright** — parallel runs, browser projects, trace viewer
- **Page Object Model** under `src/pages/`
- **pytest fixtures** in `conftest.py` (UI page objects + API clients)
- **API client layer** under `src/api/` (Restful Booker)
- **Multi-env config** via `python-dotenv` — qa, stg, prod, dev, api
- **Test data factories** with `Faker`
- **Structured logging** to console + `logs/combined.log`
- **Custom HTML Reporter** (`utils/custom_reporter.py`) — TTA-branded summary
- **Allure** via `allure-pytest`
- **Marker-based execution** — `@pytest.mark.p0`, `@pytest.mark.e2e`, `@pytest.mark.api`, `@pytest.mark.ui`
- **Cross-browser** via pytest-playwright (`--browser chromium|firefox|webkit`)
- **Quality gates** — `mypy` + `ruff`

---

## Folder Structure

```
AdvancePlaywrightFramework1x/
├── conftest.py                # Playwright + page object + API fixtures
├── pyproject.toml             # pytest, ruff, mypy config
├── requirements.txt
├── src/
│   ├── api/                   # API clients
│   ├── config/                # Env loaders + credentials
│   ├── pages/                 # Page Object Model classes
│   ├── testdata/              # Data factories + JSON schemas
│   ├── tests/                 # pytest spec files
│   │   ├── e2e/               # TTACart UI tests
│   │   └── api_tests/         # Restful Booker API layers 1–5
│   └── utils/                 # Logger, ApiHelper, schema validator, reporter
└── rules/                     # Agent/contributor rules
```

---

## Quick Start

See the full **[User Guide](./docs/USER_GUIDE.md)** for setup, writing tests, fixtures, reporting, and troubleshooting.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install --with-deps chromium
cp .env.example .env   # optional — fill TTACart creds
pytest
```

---

## Commands

| Command | Purpose |
|--------|---------|
| `pytest` | Run all tests |
| `pytest -m p0` | Priority 0 tests |
| `pytest -m e2e` | E2E tagged tests |
| `pytest -m api` | API tests only |
| `pytest -m ui` | UI tests only |
| `pytest --headed` | Headed browser |
| `mypy src` | Type check |
| `ruff check src` | Lint |
| `ruff format src` | Format |

---

## Environment Configuration

Copy `.env.example` to `.env` and set:

- `STANDARD_USER` / `TTA_SECRET` — TTACart login
- `TTA_ENV` — `qa` (default), `stg`, `prod`, `dev`, `api`
- `BASE_URL` — overrides all environment URLs
- `API_BASE_URL` — Restful Booker base (default: `https://restful-booker.herokuapp.com`)
- `LOG_LEVEL` — logging verbosity

---

## API Testing Layers

| Layer | Folder | Pattern |
|-------|--------|---------|
| 1 Raw | `01_restfulbooker_raw/` | Direct `request` calls |
| 2 Helper | `02_restfulbooker_api_helper/` | `ApiHelper` wrapper |
| 3 Client | `03_restfulbooker_fixture_e2e/` | `BookingApi` + fixtures |
| 4 JSONPath | `04_jsonpath_plus/` | `jsonpath-ng` queries |
| 5 Schema | `05_ajv_schema/` | `jsonschema` validation |

---

## Reporting

- **TTA HTML** — `tta-report/report_<timestamp>.html`
- **JSON results** — `test-results/results.json`
- **Allure** — enable with `pytest --alluredir=allure-results`
- **Playwright traces** — on retry (pytest-playwright defaults)

---

## Verification (required after test changes)

```bash
mypy src && ruff check src
```

See [rules/test-quality-checks.md](./rules/test-quality-checks.md) and [AGENTS.md](./AGENTS.md).
