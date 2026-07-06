# Test Quality Checks

After ANY change in `src/tests/**`, you MUST run:

```bash
mypy src
ruff check src
```

Both must pass (exit 0). Do not report work complete until verified.

## Test conventions

- Tag every test: `@pytest.mark.p0`, `@pytest.mark.p1`, `@pytest.mark.e2e`, `@pytest.mark.smoke`, or `@pytest.mark.lor`.
- No `pytest.mark.skip` without ticket reference.
- Page Object Model — no raw selectors in specs.
- Use `logger` from `utils.logger` instead of `print`.
- Use package imports (`from pages...`, `from utils...`) — no fragile relative path hacks.
