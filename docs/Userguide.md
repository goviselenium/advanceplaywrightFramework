# User Guide — Advance Playwright Framework 1.x

> **Audience:** QA engineers, SDETs, and developers writing or running tests  
> **Prerequisites:** Node.js 18+, basic TypeScript, familiarity with Playwright concepts

This guide covers installation, daily workflows, writing UI and API tests, reporting, and troubleshooting. For the build roadmap and architecture, see [Implementationplan.md](./Implementationplan.md).

---

## Table of Contents

1. [Quick Start](#1-quick-start)
2. [Project Layout](#2-project-layout)
3. [Environment Configuration](#3-environment-configuration)
4. [Running Tests](#4-running-tests)
5. [Writing UI Tests](#5-writing-ui-tests)
6. [Writing API Tests](#6-writing-api-tests)
7. [Page Objects](#7-page-objects)
8. [Fixtures](#8-fixtures)
9. [Test Data](#9-test-data)
10. [Logging](#10-logging)
11. [Tags & Filtering](#11-tags--filtering)
12. [Reporting](#12-reporting)
13. [Quality Checks](#13-quality-checks)
14. [Debugging](#14-debugging)
15. [CI/CD](#15-cicd)
16. [Troubleshooting](#16-troubleshooting)
17. [FAQ](#17-faq)

---

## 1. Quick Start

### Install

```bash
git clone https://github.com/PramodDutta/AdvancePlaywrightFramework1x.git
cd AdvancePlaywrightFramework1x
npm install
npx playwright install --with-deps
```

### Configure environment

```bash
cp .env.example .env
```

Edit `.env`:

```dotenv
STANDARD_USER=standard_user
TTA_SECRET=tta_secret
TTA_ENV=qa
LOG_LEVEL=info
```

### Run all tests

```bash
npm test
```

### View reports

```bash
npm run test:report          # Playwright HTML
npm run test:allure          # Allure (requires Allure CLI installed)
# TTA custom report: open tta-report/report_<timestamp>.html in a browser
```

---

## 2. Project Layout

| Path | What goes here |
|------|----------------|
| `src/pages/` | Page Object classes — locators and UI actions |
| `src/fixtures/` | Custom Playwright fixtures (Page Object injection) |
| `src/tests/e2e/` | UI end-to-end specs |
| `src/tests/apiTests/` | API specs (run with `--project=api`) |
| `src/api/` | Typed API clients (e.g. `BookingApi`) |
| `src/utils/` | Logger, ApiHelper, DataGenerator, reporters |
| `src/config/` | Credentials and env accessors |
| `src/testdata/` | JSON schemas, payload factories, CSV/JSON/XLSX |
| `rules/` | Mandatory conventions (read before adding tests) |

### Path aliases

Always use aliases — never `../../../` imports:

```typescript
import { LoginPage } from '@pages/LoginPage';
import { test, expect } from '@fixtures/test-base';
import logger from '@utils/logger';
import { credentials } from '@config/credentials';
```

| Alias | Resolves to |
|-------|-------------|
| `@api/*` | `src/api/*` |
| `@config/*` | `src/config/*` |
| `@fixtures/*` | `src/fixtures/*` |
| `@pages/*` | `src/pages/*` |
| `@testdata/*` | `src/testdata/*` |
| `@tests/*` | `src/tests/*` |
| `@utils/*` | `src/utils/*` |

---

## 3. Environment Configuration

Environment variables are loaded from `.env` by `playwright.config.ts` via `dotenv`.

### Supported variables

| Variable | Default | Description |
|----------|---------|-------------|
| `TTA_ENV` | `qa` | Target environment: `qa`, `stg`, `prod`, `dev`, `api` |
| `BASE_URL` | — | Overrides all env-specific URLs when set |
| `QA_BASE_URL` | `https://app.thetestingacademy.com` | QA app URL |
| `STG_BASE_URL` | `https://stage.thetestingacademy.com` | Staging URL |
| `PROD_BASE_URL` | `https://app.thetestingacademy.com` | Production URL |
| `DEV_BASE_URL` | `http://localhost:3000` | Local dev URL |
| `API_BASE_URL` | `https://restful-booker.herokuapp.com` | Restful Booker API |
| `STANDARD_USER` | — | TTACart login username |
| `TTA_SECRET` | — | TTACart login password |
| `LOG_LEVEL` | `info` | Winston log level: `error`, `warn`, `info`, `debug` |
| `TEST_ENV` | — | Shown in TTA report environment bar |
| `TEST_AUTHOR` | — | Shown in TTA report |

### Switch environments

```bash
# Run against staging
TTA_ENV=stg npm test

# Run API tests only
TTA_ENV=api npx playwright test --project=api

# Override base URL entirely
BASE_URL=https://my-app.example.com npm test
```

### Credentials

TTACart login credentials are read from `@config/credentials`:

```typescript
import { credentials } from '@config/credentials';

await loginPage.loginAs(credentials.standardUser, credentials.password);
```

---

## 4. Running Tests

### Common commands

| Command | What it does |
|---------|--------------|
| `npm test` | All tests, all projects |
| `npm run test:chromium` | UI tests on Chromium only |
| `npm run test:headed` | Run with visible browser |
| `npm run test:ui` | Playwright UI mode (interactive) |
| `npm run test:debug` | Playwright Inspector |
| `npm run test:p0` | Tests tagged `@p0` |
| `npm run test:p1` | Tests tagged `@p1` |
| `npm run test:e2e` | Tests tagged `@e2e` |
| `npm run test:lor` | Tests tagged `@lor` |
| `npm run test:report` | Open Playwright HTML report |
| `npm run test:allure` | Generate and open Allure report |
| `npm run clean` | Remove reports, results, cache |

### Run a single file

```bash
# UI test
npx playwright test src/tests/e2e/e2e-checkout.spec.ts --project=chromium

# API test
npx playwright test src/tests/apiTests/01_restfulbooker_raw/crud.spec.ts --project=api
```

### Filter by tag or name

```bash
npx playwright test --grep "@smoke"
npx playwright test --grep-invert "@flaky"
npx playwright test -g "checkout"
```

### Playwright projects

| Project | Runs |
|---------|------|
| `api` | `src/tests/apiTests/**/*.spec.ts` |
| `chromium` | All other specs (UI) |

API specs are isolated so they are not duplicated across browser projects.

---

## 5. Writing UI Tests

### Basic structure

```typescript
import { test, expect } from '@fixtures/test-base';
import { credentials } from '@config/credentials';
import { createLogger } from '@utils/logger';

const log = createLogger('my-feature.spec');

test.describe('@p0 @smoke Login', () => {
    test.beforeEach(async ({ loginPage }) => {
        await loginPage.open();
        await loginPage.loginAs(credentials.standardUser, credentials.password);
    });

    test('user sees inventory after login @p0', async ({ inventoryPage }) => {
        await test.step('Open inventory', async () => {
            log.info('Navigating to inventory');
            await inventoryPage.open();
        });

        await test.step('Verify page loaded', async () => {
            await inventoryPage.assertLoaded();
        });
    });
});
```

### Rules

1. **Import `test` from `@fixtures/test-base`** — Page Objects are injected automatically
2. **Tag every test** — at least one of `@p0`, `@p1`, `@e2e`, `@smoke`, `@lor`
3. **No raw selectors in specs** — use Page Object methods
4. **Wrap actions in `test.step()`** — improves TTA report readability
5. **Log with `createLogger()`** — logs appear in the HTML report
6. **Call `.open()` yourself** — fixtures provide constructed pages, not navigated ones

### E2E checkout example

The flagship E2E test lives at `src/tests/e2e/e2e-checkout.spec.ts`. It demonstrates:

- `beforeEach` login
- `DataGenerator.checkoutCustomer()` for random guest details
- `visualStep()` for per-step screenshots in the TTA report
- Full checkout flow through all Page Objects

### Per-step screenshots

Use `visualStep()` for demo and regression specs where you want a screenshot after every step:

```typescript
import { visualStep } from '@utils/visualStep';

await visualStep(page, 'Open the cart', async () => {
    await cartPage.open();
    expect(await cartPage.rowCount()).toBe(1);
});
```

---

## 6. Writing API Tests

API tests live under `src/tests/apiTests/` and run with `--project=api`.

### Layer 1 — Raw Playwright `request`

Best for learning. Uses the built-in `request` fixture directly:

```typescript
import { test, expect } from '@playwright/test';

test('GET /booking returns 200 @p0', async ({ request }) => {
    const response = await request.get('/booking');
    expect(response.status()).toBe(200);
});
```

Location: `src/tests/apiTests/01_restfulbooker_raw/`

### Layer 2 — ApiHelper

Shared HTTP wrapper with retry, status helpers, and typed JSON parsing:

```typescript
import { test, expect } from '@playwright/test';
import { ApiHelper } from '@utils/ApiHelper';

test('POST /booking creates a booking @p0', async ({ request }) => {
    const api = new ApiHelper(request);
    const response = await api.post('/booking', {
        firstname: 'Pramod',
        lastname: 'Dutta',
        totalprice: 111,
        depositpaid: true,
        bookingdates: { checkin: '2026-04-01', checkout: '2026-04-10' },
        additionalneeds: 'Breakfast',
    });

    expect(api.isSuccess(response)).toBe(true);
});
```

Location: `src/tests/apiTests/02_restfulbooker_apiHelper/`

### Layer 3 — BookingApi + fixtures

Typed client with auth, CRUD, and fixture-injected token:

```typescript
import { test, expect } from '@fixtures/booker.fixture';
import { buildBooking } from '@testdata/booking.data';

test('update booking @p0', async ({ bookingApi, bookerToken }) => {
    const created = await bookingApi.createBooking(buildBooking());
    const updated = await bookingApi.updateBooking(
        created.bookingid,
        buildBooking({ firstname: 'Updated' }),
        bookerToken,
    );
    expect(updated.firstname).toBe('Updated');
});
```

Location: `src/tests/apiTests/03_restfulbooker_fixture_e2e/`

### Serial CRUD flows

For multi-step API flows, use `test.describe.serial` and a shared state object:

```typescript
interface BookingFlowState {
    token?: string;
    bookingId?: number;
}

test.describe.serial('Restful Booker CRUD @p0', () => {
    const state: BookingFlowState = {};

    test('create token', async ({ request }) => { /* set state.token */ });
    test('create booking', async ({ request }) => { /* set state.bookingId */ });
    test('update booking', async ({ request }) => { /* use state */ });
});
```

### JSONPath queries

Query nested JSON responses with `jsonpath-plus`:

```typescript
import { JSONPath } from 'jsonpath-plus';

const cheapBooks = JSONPath({
    path: '$.store.book[?(@.price < 10)]',
    json: data,
});
```

See `src/tests/apiTests/04_jsonpath_plus/jsonpath-cheatsheet.md` for the full operator reference.

### JSON Schema validation

Validate API responses against Draft-07 schemas with Ajv:

```typescript
import { validateSchema } from '@utils/schemaValidator';

const { valid, errorText } = validateSchema(schema, responseBody);
expect(valid, errorText).toBe(true);
```

Schemas live in `src/testdata/schemas/`. Example: `create-booking.schema.json`.

---

## 7. Page Objects

### Anatomy

Every Page Object:

1. Extends `BasePage`
2. Declares `static readonly PATH`
3. Defines `private readonly` locators in the constructor
4. Exposes `open()` and intent-named methods

```typescript
export class LoginPage extends BasePage {
    static readonly PATH = '/playwright/ttacart/index.html';

    private readonly usernameInput: Locator;

    constructor(page: Page) {
        super(page, 'LoginPage');
        this.usernameInput = page.locator('[data-test="username"]');
    }

    async open(): Promise<void> {
        await this.goto(LoginPage.PATH);
    }

    async loginAs(username: string, password: string): Promise<void> {
        this.log.info(`loginAs ${username}`);
        await this.el.fill(this.usernameInput, username);
        // ...
    }
}
```

### Available Page Objects

| Class | Path | Key methods |
|-------|------|-------------|
| `LoginPage` | `/playwright/ttacart/index.html` | `open()`, `loginAs()` |
| `InventoryPage` | `/playwright/ttacart/inventory.html` | `open()`, `addToCart()` |
| `ItemDetailPage` | item detail URL | `open()`, product actions |
| `CartPage` | `/playwright/ttacart/cart.html` | `open()`, `checkout()`, `rowCount()` |
| `CheckoutStepOnePage` | checkout step one | `fillGuest()`, `continue()` |
| `CheckoutStepTwoPage` | checkout step two | `finish()` |
| `CheckoutCompletePage` | order complete | `assertOrderComplete()` |

### Creating a new Page Object

1. Inspect the live TTACart page for `[data-test]` attributes
2. Create `src/pages/MyNewPage.ts` following `LoginPage` conventions
3. Export from `src/pages/index.ts`
4. Add a fixture in `src/fixtures/test-base.ts`
5. Run `npm run typecheck && npm run lint`

See `docs/ttacart-pom-creator/SKILL.md` for the full POM generation workflow.

### UtilElementLocator

Page Objects use `this.el` for actions. It accepts a CSS string or a Playwright `Locator`:

```typescript
await this.el.fill('[data-test="username"]', 'standard_user');
await this.el.click(this.loginButton);
await this.el.waitForVisible('[data-test="inventory-container"]');
```

---

## 8. Fixtures

### UI fixtures (`test-base.ts`)

Destructuring gives you ready-made Page Objects:

```typescript
import { test, expect } from '@fixtures/test-base';

test('add to cart', async ({ inventoryPage, cartPage }) => {
    await inventoryPage.open();
    await inventoryPage.addToCart('tta-bike-light');
    await cartPage.open();
    expect(await cartPage.rowCount()).toBe(1);
});
```

Available fixtures: `loginPage`, `inventoryPage`, `itemDetailPage`, `cartPage`, `checkoutStepOnePage`, `checkoutStepTwoPage`, `checkoutCompletePage`.

### API fixtures (`booker.fixture.ts`)

```typescript
import { test, expect } from '@fixtures/booker.fixture';

test('authenticated update @p0', async ({ bookingApi, bookerToken }) => {
    // bookingApi and bookerToken are ready to use
});
```

---

## 9. Test Data

### DataGenerator (Faker)

```typescript
import { DataGenerator } from '@utils/DataGenerator';

const { username, password } = DataGenerator.credentials();
const customer = DataGenerator.checkoutCustomer();
// { firstName, lastName, postalCode }
const profile = DataGenerator.userProfile();
```

Pinned to `@faker-js/faker@^8.4.1` (CommonJS-compatible).

### Booking payload factory

```typescript
import { buildBooking } from '@testdata/booking.data';

const payload = buildBooking({ firstname: 'Custom' });
```

### External data files

The framework supports CSV (`csv-parse`), JSON, and XLSX (`xlsx`) for data-driven tests. Place files in `src/testdata/` and load them in your spec or a helper.

---

## 10. Logging

### Global logger

```typescript
import logger from '@utils/logger';

logger.info('test started', { suite: 'checkout' });
logger.warn('slow response', { ms: 3200 });
logger.error('assertion failed', new Error('expected 1 row'));
logger.debug('payload %o', { id: 42 });
```

### Scoped logger (recommended)

```typescript
import { createLogger } from '@utils/logger';

const log = createLogger('LoginPage');
log.info('loginAs standard_user');
// 2026-07-06 08:10:23 [info] [LoginPage] loginAs standard_user
```

### Log output

| Destination | Format | Content |
|-------------|--------|---------|
| Console | Colorized, timestamped | All levels ≥ `LOG_LEVEL` |
| `logs/error.log` | JSON, rotated 5 MB × 5 | Errors only |
| `logs/combined.log` | JSON, rotated 5 MB × 5 | All levels |
| TTA HTML report | Inline in test/step panels | Test stdout from `log.info()` etc. |

**Tip:** Pair `test.step()` titles with matching `log.info()` lines — the Custom TTA reporter associates logs with steps.

---

## 11. Tags & Filtering

### Required tags

Every test must include at least one:

| Tag | Typical use |
|-----|-------------|
| `@p0` | Critical / smoke — must pass on every build |
| `@p1` | High priority regression |
| `@e2e` | Full end-to-end flows |
| `@smoke` | Quick sanity checks |
| `@lor` | Lord of the Rings themed suite |

### How to tag

```typescript
test('login with valid creds @p0 @smoke @e2e', async ({ loginPage }) => {
    // ...
});
```

Tags can also appear in `test.describe()` titles:

```typescript
test.describe('@P0 @Regression E2E @Checkout', () => { ... });
```

### Filter commands

```bash
npm run test:p0
npm run test:e2e
npx playwright test --grep "@smoke"
npx playwright test --grep "@p0|@smoke"    # OR
npx playwright test --grep-invert "@lor"   # exclude
```

---

## 12. Reporting

### Reporters at a glance

| Reporter | Output | Open with |
|----------|--------|-----------|
| **Custom TTA** | `tta-report/report_<timestamp>.html` | Browser (auto-generated every run) |
| **Playwright HTML** | `playwright-report/` | `npm run test:report` |
| **JSON** | `test-results/results.json` | CI / custom tooling |
| **Allure** | `allure-results/` → `allure-report/` | `npm run test:allure` |
| **List** | Terminal stdout | Automatic |

### TTA report features

- Stats dashboard and environment bar
- Filterable test table
- Expandable test rows with step breakdown
- Per-step console logs (when using `test.step()` + `log.info()`)
- Per-step screenshots (when using `visualStep()`)
- Screenshots gallery and run video

### Captured artifacts

| Artifact | When |
|----------|------|
| Screenshot | On failure (`screenshot: 'only-on-failure'`) |
| Per-step screenshot | Every `visualStep()` call |
| Video | Always recorded |
| Trace | On first retry |

### CI report hosting

```bash
npm run test:report:ci   # Serves Playwright HTML on 0.0.0.0:9323
```

---

## 13. Quality Checks

### Mandatory after any test change

```bash
npm run typecheck
npm run lint
```

Both must exit with code 0 before committing.

### Recommended full check

```bash
npm run typecheck && npm run lint && npm run format:check
```

### Conventions enforced

- No `test.only` / `test.skip` without a ticket reference
- No raw `console.log` — use `@utils/logger`
- No raw selectors in spec files — use Page Objects
- Path aliases only — no deep relative imports

Canonical rule source: [`rules/test-quality-checks.md`](../rules/test-quality-checks.md)

---

## 14. Debugging

### Playwright UI mode

```bash
npm run test:ui
```

Interactive runner with time travel, locator picker, and step-through.

### Debug mode (Inspector)

```bash
npm run test:debug
# Or target one file:
npx playwright test src/tests/e2e/e2e-checkout.spec.ts --debug --project=chromium
```

### Headed mode

```bash
npm run test:headed
```

### Trace viewer

Traces are captured on first retry. After a failed retried test:

```bash
npx playwright show-trace test-results/<folder>/trace.zip
```

### Codegen (record new actions)

```bash
npx playwright codegen https://app.thetestingacademy.com/playwright/ttacart/index.html
```

Use codegen to explore selectors, then move logic into Page Objects.

---

## 15. CI/CD

GitHub Actions workflow: `.github/workflows/playwright.yml`

- Triggers on push/PR to `main` / `master`
- Runs `npm ci`, installs browsers, executes `npx playwright test`
- Uploads `playwright-report/` as a 30-day artifact

### CI behavior differences

| Setting | Local | CI |
|---------|-------|-----|
| Retries | 0 | 2 |
| Workers | Auto | 4 |
| `forbidOnly` | Off | On (fails if `test.only` present) |

---

## 16. Troubleshooting

### Login fails / empty credentials

**Symptom:** TTACart login does nothing or fails immediately.

**Fix:** Ensure `.env` exists with valid values:

```dotenv
STANDARD_USER=standard_user
TTA_SECRET=tta_secret
```

### `Cannot find module '@pages/...'`

**Symptom:** TypeScript or runtime import errors on aliases.

**Fix:** Verify `tsconfig.json` paths and run from project root. Use `npm run typecheck` to surface path issues.

### API tests fail with connection errors

**Symptom:** `ECONNREFUSED` or timeout on Restful Booker.

**Fix:** The public Heroku instance can be slow or unavailable. Retry, or set a stable `API_BASE_URL`:

```bash
API_BASE_URL=https://restful-booker.herokuapp.com npx playwright test --project=api
```

### Tests pass locally but fail in CI

**Checks:**

1. Is `.env` configured in CI secrets? (credentials, URLs)
2. Are retries helping? CI uses 2 retries by default
3. Check uploaded `playwright-report/` artifact for traces and screenshots

### `forbidOnly` failure in CI

**Symptom:** CI fails with "forbidOnly" error.

**Fix:** Remove any `test.only()` or `describe.only()` left from local debugging.

### Allure command not found

**Symptom:** `npm run test:allure` fails.

**Fix:** Install Allure CLI:

```bash
# macOS
brew install allure

# Windows
scoop install allure
```

### Lint or typecheck errors after adding a test

```bash
npm run lint:fix          # Auto-fix ESLint issues
npm run format            # Auto-format with Prettier
npm run typecheck         # Re-check types
```

---

## 17. FAQ

**Q: Do I use `new LoginPage(page)` or fixtures?**  
A: Prefer fixtures (`import { test } from '@fixtures/test-base'`). Fixtures centralize construction — if a constructor changes, you update one file.

**Q: Why don't fixtures call `.open()` for me?**  
A: Different tests reach pages in different orders (direct URL vs. UI navigation). Specs own the navigation flow.

**Q: Can I put assertions in Page Objects?**  
A: Light assertions like `assertLoaded()` are fine. Heavy business assertions belong in specs.

**Q: Which import for API tests?**  
A: Raw layer → `@playwright/test`. Helper layer → `@playwright/test` + `ApiHelper`. Client layer → `@fixtures/booker.fixture`.

**Q: How do I add a new browser project?**  
A: Uncomment the desired project block in `playwright.config.ts` (Firefox, WebKit, Mobile Chrome), then run `npx playwright install`.

**Q: Where is the module layer from the architecture doc?**  
A: Deferred in 1.x. Flow orchestration lives in specs and Page Object methods. See [Implementationplan.md](./Implementationplan.md) Phase 2.

**Q: What AI tools know the project rules?**  
A: `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `.github/copilot-instructions.md`, and files under `.cursor/rules/`, `.windsurf/rules/`, `.augment/rules/`.

---

## Related documents

| Document | Purpose |
|----------|---------|
| [Implementationplan.md](./Implementationplan.md) | Build order, phases, verification checklist |
| [architecture.md](./architecture.md) | Original framework specification |
| [phase1/prompts.md](./phase1/prompts.md) | Step-by-step Phase 1 replay |
| [../README.md](../README.md) | Feature overview and deep dives |
| [ttacart-pom-creator/SKILL.md](./ttacart-pom-creator/SKILL.md) | Generate new Page Objects from live pages |

---

*User guide maintained by The Testing Academy. For questions or course material, visit [thetestingacademy.com](https://thetestingacademy.com).*
