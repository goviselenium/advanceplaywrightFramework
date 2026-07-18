# AGENTS.md

Universal agent instructions — read by Google Antigravity, OpenAI Codex, Aider, Jules, Cursor, and other AGENTS.md-compatible tools.

Project: **AdvancePlaywrightFramework1x** — Playwright TypeScript framework.

## Hard rules

### Adding/modifying tests under `src/tests/**`

After ANY test file change, you MUST run:

```bash
npm run typecheck
npm run lint
```

Both must pass (exit 0) before reporting work complete.

## Project structure

- `src/api/` — API clients
- `src/config/` — env/config loaders
- `src/fixtures/` — Playwright fixtures
- `src/pages/` — Page Objects
- `src/testdata/` — CSV/JSON/XLSX test data
- `src/tests/` — spec files
- `src/utils/` — helpers (logger, CustomReporter)

## Path aliases (tsconfig)

`@api/*`, `@config/*`, `@fixtures/*`, `@pages/*`, `@testdata/*`, `@tests/*`, `@utils/*`

Use aliases — no `../../../` imports.

## Test conventions

- Every test carries a tag: `@p0`, `@p1`, `@e2e`, `@smoke`, or `@lor`.
- No `test.only` / `test.skip` without ticket reference.
- Page Object Model — no raw selectors in spec files.
- Use `logger` from `@utils/logger` instead of `console.log`.

## NPM scripts

| Script | Purpose |
|--------|---------|
| `test` | run all |
| `test:ui` | Playwright UI mode |
| `test:chromium` / `test:firefox` / `test:webkit` | per-browser |
| `test:debug` | inspector |
| `test:p0` / `test:p1` / `test:e2e` / `test:lor` | tagged runs |
| `test:report` | open HTML report |
| `typecheck` | tsc --noEmit |
| `lint` / `lint:fix` | ESLint |
| `format` / `format:check` | Prettier |
| `build` | tsc compile |
| `clean` | wipe reports/cache |

## Verification before completion

Run before reporting any task done:

```bash
npm run typecheck && npm run lint
```

## Full rules

See [rules/](./rules/) for canonical rule source.

## Cursor Cloud specific instructions

This repo is a **Playwright test framework** — there is no local app to boot. Tests run
against externally hosted targets over the network:

- **UI/E2E** (`chromium` project, `src/tests/e2e/**`) → TTACart demo store at
  `https://app.thetestingacademy.com/playwright/ttacart` (public creds `standard_user` /
  `tta_secret`).
- **API** (`api` project, `src/tests/apiTests/**`) → `restful-booker.herokuapp.com` and
  `gorest.in`.

Setup (deps + Playwright browsers) is handled by the startup update script. Notes:

- **`.env` is gitignored.** The update script creates it from `.env.example` (public demo
  creds) if missing. `credentials.ts` falls back to empty strings, so without `.env` the
  UI login silently fails.
- **API project needs `TTA_ENV=api`.** The default `baseURL` resolves to the UI site
  (`app.thetestingacademy.com`), so relative-path API specs fail unless you run
  `TTA_ENV=api npx playwright test --project=api`. Standard `npm test` runs both projects
  and the raw-relative API specs will fail against the wrong base URL — this is expected.
- **E2E checkout is flaky by design of the live target.** After login the app does a
  client-side redirect that races the framework's explicit `page.goto`, causing an
  intermittent `net::ERR_ABORTED` on the first inventory navigation (aggravated by the
  site's 308 `.html`→extensionless redirects). Run with retries like CI does:
  `CI=true npx playwright test` or add `--retries=2`. The full checkout flow passes on
  retry (order-complete "Thank you for your order!" page).
- A couple of API specs (`newcontext_api` hitting `gorest.in/public/v2/users/1001`) depend
  on external data that can 404 — pre-existing, not an environment problem.
- Standard commands (lint/typecheck/build/test scripts) are documented above and in
  `README.md`; no need to duplicate them here.
