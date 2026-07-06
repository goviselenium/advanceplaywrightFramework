# Test Quality Checks

After ANY change in `src/tests/**`, you MUST run:

```bash
mypy src
ruff check src
```

Both must pass (exit 0). Do not report work complete until verified.
