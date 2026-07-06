# Project Rules for Claude

**ALWAYS read [rules/](./rules/) before changing code.**

## Hard rules

### Adding/modifying tests under `src/tests/**`

After ANY test file change, you MUST run:

```bash
mypy src
ruff check src
```

Both must pass (exit 0) before reporting task complete. See [rules/test-quality-checks.md](./rules/test-quality-checks.md).

## Project structure

- `src/api/` — API clients
- `src/config/` — env/config loaders
- `conftest.py` — pytest fixtures
- `src/pages/` — Page Objects
- `src/testdata/` — test data factories and schemas
- `src/tests/` — pytest spec files
- `src/utils/` — helpers (logger, CustomReporter)

## Imports

Use package imports from `src/` (`from pages...`, `from utils...`, etc.).
