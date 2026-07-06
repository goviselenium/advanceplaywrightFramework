# AGENTS.md

Universal agent instructions — read by Google Antigravity, OpenAI Codex, Aider, Jules, Cursor, and other AGENTS.md-compatible tools.

Project: **AdvancePlaywrightFramework1x** — Playwright Python framework.

## Hard rules

### Adding/modifying tests under `src/tests/**`

After ANY test file change, you MUST run:

```bash
mypy src
ruff check src
```

Both must pass (exit 0) before reporting work complete.

## Project structure

- `src/api/` — API clients
- `src/config/` — env/config loaders
- `conftest.py` — pytest fixtures (UI page objects + API clients)
- `src/pages/` — Page Objects
- `src/testdata/` — JSON schemas and data factories
- `src/tests/` — pytest spec files
- `src/utils/` — helpers (logger, custom reporter, ApiHelper)

## Imports

`pythonpath = src` in `pyproject.toml`. Import as:

- `from pages.login_page import LoginPage`
- `from utils.logger import create_logger`
- `from api.booking_api import BookingApi`

## Test conventions

- Every test carries a marker: `@pytest.mark.p0`, `@pytest.mark.p1`, `@pytest.mark.e2e`, `@pytest.mark.smoke`, or `@pytest.mark.lor`.
- No `pytest.mark.skip` without ticket reference.
- Use Page Object Model — no raw selectors in spec files.
- Use `logger` from `utils.logger` instead of `print`.

## Commands

| Command | Purpose |
|--------|---------|
| `pytest` | run all tests |
| `pytest -m p0` | priority 0 |
| `pytest -m e2e` | e2e tagged |
| `pytest -m api` | API tests only |
| `pytest -m ui` | UI tests only |
| `pytest --headed` | headed browser |
| `mypy src` | type check |
| `ruff check src` | lint |
| `ruff format src` | format |

## Verification before completion

```bash
mypy src && ruff check src
```

## Full rules

See [rules/](./rules/) for canonical rule source.
