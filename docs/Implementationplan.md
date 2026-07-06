# Implementation Plan — Advance Playwright Framework 1.x

> **Project:** AdvancePlaywrightFramework1x  
> **Stack:** Playwright 1.60 · TypeScript 5.x · Node 18+  
> **Author:** Pramod Dutta — [The Testing Academy](https://thetestingacademy.com)

This document is the canonical implementation plan for building, extending, and maintaining the framework. It maps architectural intent to the files that exist today, defines the build order for new contributors, and lists verification gates before any release.

---

## Table of Contents

1. [Objective](#1-objective)
2. [Architecture Overview](#2-architecture-overview)
3. [Implementation Status](#3-implementation-status)
4. [Build Order](#4-build-order)
5. [Layer Specifications](#5-layer-specifications)
6. [Phase Roadmap](#6-phase-roadmap)
7. [File Inventory](#7-file-inventory)
8. [Dependencies](#8-dependencies)
9. [Quality Gates](#9-quality-gates)
10. [CI/CD Plan](#10-cicd-plan)
11. [Known Gaps & Future Work](#11-known-gaps--future-work)
12. [Verification Checklist](#12-verification-checklist)

---

## 1. Objective

Deliver a **production-ready, batteries-included** Playwright + TypeScript automation framework that:

- Runs immediately after `npm install` and `npx playwright install --with-deps`
- Separates concerns: **Pages** (locators + UI actions) → **Tests** (orchestration) with supporting **API**, **fixtures**, **utils**, and **config** layers
- Supports **UI** (TTACart demo app) and **API** (Restful Booker) testing
- Ships **multi-reporter** output (Custom TTA HTML, Playwright HTML, JSON, Allure)
- Enforces **typecheck + lint** on every test change
- Is **CI-ready** with retries, parallel workers, and artifact publishing

### Non-negotiable rules

| Rule | Enforcement |
|------|-------------|
| Locators live only in Page Objects | No `page.locator()` in spec files |
| Use path aliases (`@pages`, `@utils`, …) | No `../../../` imports |
| Use `logger` from `@utils/logger` | No raw `console.log` |
| Every test carries a tag | `@p0`, `@p1`, `@e2e`, `@smoke`, or `@lor` |
| Run `typecheck` + `lint` after test changes | Documented in `rules/`, `AGENTS.md`, AI agent configs |

---

## 2. Architecture Overview

### Execution flow

```mermaid
flowchart LR
    subgraph Tests
        UI[src/tests/e2e]
        API[src/tests/apiTests]
    end
    subgraph Injection
        FIX[fixtures/test-base.ts]
        BFIX[fixtures/booker.fixture.ts]
    end
    subgraph Core
        POM[src/pages]
        API_CLIENT[src/api]
        UTILS[src/utils]
    end
    subgraph Config
        ENV[.env + playwright.config.ts]
        CREDS[src/config/credentials.ts]
    end
    subgraph Output
        TTA[tta-report]
        PW[playwright-report]
        ALL[allure-results]
    end

    UI --> FIX --> POM --> Browser
    API --> BFIX --> API_CLIENT --> UTILS
    ENV --> Tests
    CREDS --> UI
    Tests --> TTA
    Tests --> PW
    Tests --> ALL
```

### Layer model

The framework uses a **Page Object Model (POM)** architecture. The original build specification (`docs/architecture.md`) described a 3-layer Pages → Modules → Tests split. The shipped **1.x** implementation consolidates business flow into Page Object methods and test specs, with fixtures for dependency injection:

| Layer | Location | Responsibility |
|-------|----------|----------------|
| **Configuration** | `playwright.config.ts`, `.env`, `src/config/` | Env resolution, credentials, base URLs |
| **Pages** | `src/pages/` | Locators, navigation, single-page UI actions |
| **Fixtures** | `src/fixtures/` | Inject Page Objects and API clients into tests |
| **API** | `src/api/` + `src/utils/ApiHelper.ts` | Typed REST clients and HTTP helpers |
| **Utilities** | `src/utils/` | Logger, data generation, schema validation, reporting |
| **Test data** | `src/testdata/` | Factories, JSON schemas, CSV/JSON/XLSX files |
| **Tests** | `src/tests/` | Specs — orchestrate pages/APIs, assertions, tags |
| **Reporting** | `src/utils/CustomReporter.ts` + Playwright reporters | HTML, JSON, Allure, TTA branded output |

### Playwright projects

| Project | `testMatch` / `testIgnore` | Purpose |
|---------|---------------------------|---------|
| `api` | `src/tests/apiTests/**/*.spec.ts` | Request-only tests, no browser duplication |
| `chromium` | Ignores `apiTests/**` | UI tests on Desktop Chrome |

Firefox, WebKit, and Mobile Chrome projects are defined in config comments and can be enabled when cross-browser runs are needed.

---

## 3. Implementation Status

### Completed (Phase 1 — Foundation)

| Component | Status | Key files |
|-----------|--------|-----------|
| Project scaffold | ✅ Done | `package.json`, `tsconfig.json`, `playwright.config.ts` |
| Path aliases | ✅ Done | `@api`, `@config`, `@fixtures`, `@pages`, `@testdata`, `@tests`, `@utils` |
| Environment config | ✅ Done | `.env.example`, `playwright.config.ts` (`resolveBaseURL`) |
| Credentials loader | ✅ Done | `src/config/credentials.ts` |
| Winston logger | ✅ Done | `src/utils/logger.ts` |
| Element wrapper | ✅ Done | `src/utils/UtilElementLocator.ts` |
| Base page + TTACart POMs | ✅ Done | `src/pages/*.ts` (Login, Inventory, Cart, Checkout, ItemDetail) |
| UI fixtures | ✅ Done | `src/fixtures/test-base.ts` |
| Data generator (Faker) | ✅ Done | `src/utils/DataGenerator.ts` |
| Visual step helper | ✅ Done | `src/utils/visualStep.ts` |
| Custom TTA reporter | ✅ Done | `src/utils/CustomReporter.ts` |
| E2E checkout spec | ✅ Done | `src/tests/e2e/e2e-checkout.spec.ts` |
| API raw layer | ✅ Done | `src/tests/apiTests/01_restfulbooker_raw/` |
| API helper layer | ✅ Done | `src/utils/ApiHelper.ts`, `02_restfulbooker_apiHelper/` |
| API client layer | ✅ Done | `src/api/BookingApi.ts`, `03_restfulbooker_fixture_e2e/` |
| JSONPath examples | ✅ Done | `04_jsonpath_plus/` |
| Ajv schema validation | ✅ Done | `src/utils/schemaValidator.ts`, `05_ajv_schema/` |
| Booker fixtures | ✅ Done | `src/fixtures/booker.fixture.ts` |
| ESLint + Prettier + tsc | ✅ Done | `eslint.config.mjs`, npm scripts |
| AI agent rules | ✅ Done | `AGENTS.md`, `CLAUDE.md`, `.cursor/rules/`, etc. |
| GitHub Actions CI | ✅ Done | `.github/workflows/playwright.yml` |
| Docker placeholder | ✅ Done | `Dockerfile` |

### Not yet implemented (from original architecture spec)

| Component | Status | Notes |
|-----------|--------|-------|
| `src/modules/` layer | ⏳ Deferred | Business logic currently lives in Page Objects + specs |
| `src/config/index.ts` typed env accessor | ⏳ Deferred | Env read directly in `playwright.config.ts` and `credentials.ts` |
| `src/config/authors.ts`, `test-groups.ts` | ⏳ Deferred | Tags used inline in specs instead |
| `WaitHelper.ts` | ⏳ Deferred | Playwright auto-wait + `UtilElementLocator` cover most cases |
| Cross-browser projects (Firefox, WebKit, Mobile) | ⏳ Commented out | Enable in `playwright.config.ts` when needed |
| `CONTRIBUTING.md` | ⏳ Deferred | Conventions documented in `README.md` and `rules/` |
| Supplementary docs (`QUICK_REFERENCE.md`, etc.) | ⏳ Partial | See `Userguide.md` (this PR) |

---

## 4. Build Order

Follow this sequence when bootstrapping from scratch or onboarding a new environment.

### Step 1 — Tooling & config

```bash
# 1. Clone and install
git clone https://github.com/PramodDutta/AdvancePlaywrightFramework1x.git
cd AdvancePlaywrightFramework1x
npm install
npx playwright install --with-deps

# 2. Environment
cp .env.example .env
# Edit .env — set STANDARD_USER, TTA_SECRET, optional TTA_ENV / BASE_URL
```

Files to create first:

1. `package.json` — scripts and devDependencies
2. `tsconfig.json` — strict mode + path aliases
3. `playwright.config.ts` — projects, reporters, `resolveBaseURL()`
4. `.env.example`, `.gitignore`
5. `eslint.config.mjs`

### Step 2 — Utilities (no test dependency)

| Order | File | Purpose |
|-------|------|---------|
| 1 | `src/utils/logger.ts` | Winston console + file logging |
| 2 | `src/utils/UtilElementLocator.ts` | Locator action wrapper |
| 3 | `src/utils/DataGenerator.ts` | Faker-based test data |
| 4 | `src/utils/ApiHelper.ts` | HTTP GET/POST/PUT/PATCH/DELETE + retry |
| 5 | `src/utils/schemaValidator.ts` | Ajv Draft-07 validation |
| 6 | `src/utils/visualStep.ts` | Per-step screenshots |
| 7 | `src/utils/CustomReporter.ts` | TTA HTML reporter |

### Step 3 — Configuration

| File | Purpose |
|------|---------|
| `src/config/credentials.ts` | TTACart login creds from `.env` |

### Step 4 — Page Objects

1. `src/pages/BasePage.ts` — abstract parent (`page`, `el`, `log`, `goto`)
2. Individual pages — `LoginPage`, `InventoryPage`, `CartPage`, etc.
3. `src/pages/index.ts` — barrel exports

**Convention:** `data-test` locators as `private readonly` fields; `open()` + intent methods (`loginAs`, `addToCart`, …).

### Step 5 — Fixtures

| File | Fixtures exposed |
|------|------------------|
| `src/fixtures/test-base.ts` | All TTACart Page Objects |
| `src/fixtures/booker.fixture.ts` | `bookingApi`, `bookerToken` |

### Step 6 — API layer

1. `src/api/BookingApi.ts` — typed Restful Booker client
2. `src/testdata/booking.data.ts` — payload factory
3. `src/testdata/schemas/*.schema.json` — Ajv schemas

### Step 7 — Tests

| Suite | Location | Project |
|-------|----------|---------|
| E2E UI | `src/tests/e2e/` | `chromium` |
| API raw | `src/tests/apiTests/01_restfulbooker_raw/` | `api` |
| API helper | `src/tests/apiTests/02_restfulbooker_apiHelper/` | `api` |
| API client + fixture | `src/tests/apiTests/03_restfulbooker_fixture_e2e/` | `api` |
| JSONPath | `src/tests/apiTests/04_jsonpath_plus/` | `api` |
| Schema validation | `src/tests/apiTests/05_ajv_schema/` | `api` |

### Step 8 — Rules & documentation

1. `rules/test-quality-checks.md`
2. `AGENTS.md`, `CLAUDE.md`, agent-specific rule files
3. `README.md`, `docs/architecture.md`, `docs/Userguide.md`

### Step 9 — Verify

```bash
npm run typecheck
npm run lint
npm test
npm run test:report   # Playwright HTML
# TTA report auto-generated at tta-report/report_<timestamp>.html
```

---

## 5. Layer Specifications

### 5.1 Page Objects (`src/pages/`)

**Rules:**

- Extend `BasePage`
- Locators as `private readonly` `Locator` fields (constructed in constructor)
- Only single-purpose UI actions — no multi-page orchestration
- Use `this.el` (`UtilElementLocator`) for clicks, fills, waits
- Use `this.log` for scoped debug/info lines
- Expose `static readonly PATH` and `open()` for navigation

**Template:**

```typescript
import { Locator, Page } from '@playwright/test';
import { BasePage } from './BasePage';

export class ExamplePage extends BasePage {
    static readonly PATH = '/playwright/ttacart/example.html';

    private readonly submitButton: Locator;

    constructor(page: Page) {
        super(page, 'ExamplePage');
        this.submitButton = page.locator('[data-test="submit"]');
    }

    async open(): Promise<void> {
        await this.goto(ExamplePage.PATH);
    }

    async submit(): Promise<void> {
        this.log.info('submit');
        await this.el.click(this.submitButton);
    }
}
```

### 5.2 Fixtures (`src/fixtures/`)

**UI fixture pattern** (`test-base.ts`):

- Extend Playwright `test` with one fixture per Page Object
- Fixtures provide **constructed** instances — specs call `.open()` themselves
- Export `test` and `expect` from the same module

**API fixture pattern** (`booker.fixture.ts`):

- `bookingApi` — `BookingApi` instance bound to `request`
- `bookerToken` — pre-authenticated token via `bookingApi.auth()`

### 5.3 API layer

Three learning layers (increasing abstraction):

| Layer | When to use |
|-------|-------------|
| Raw `request` fixture | Learning Playwright API testing fundamentals |
| `ApiHelper` | Shared HTTP verbs, retries, status helpers |
| `BookingApi` + fixtures | Production-style typed clients and reusable flows |

### 5.4 Tests (`src/tests/`)

**Every spec must:**

- Import `test` from `@fixtures/test-base` (UI) or `@playwright/test` / `@fixtures/booker.fixture` (API)
- Include at least one tag: `@p0`, `@p1`, `@e2e`, `@smoke`, `@lor`
- Wrap logical actions in `test.step()` or `visualStep()`
- Use Page Objects — never raw selectors in specs
- Use `createLogger()` for log lines surfaced in TTA report

### 5.5 Reporting

| Reporter | Output path | When generated |
|----------|-------------|----------------|
| Custom TTA | `tta-report/report_<timestamp>.html` | Every run |
| Playwright HTML | `playwright-report/` | Every run |
| JSON | `test-results/results.json` | Every run |
| Allure | `allure-results/` → `allure-report/` | Every run; open via `npm run test:allure` |

**Artifacts** (from `playwright.config.ts`):

- Screenshot on failure
- Video always on
- Trace on first retry
- Per-step screenshots via `visualStep()`

---

## 6. Phase Roadmap

### Phase 1 — Foundation ✅ (Complete)

- Tooling, config, logger, POMs, fixtures, E2E checkout, API layers 01–05
- Custom reporter, Allure, CI workflow, agent rules
- Documented in `docs/phase1/prompts.md`

### Phase 2 — Scale & harden (Planned)

| Task | Priority | Description |
|------|----------|-------------|
| Enable cross-browser projects | P1 | Uncomment Firefox, WebKit, Mobile in `playwright.config.ts` |
| Centralized env module | P1 | `src/config/index.ts` — typed `process.env` accessor |
| Auth fixture (pre-logged-in session) | P1 | Skip repeated UI login in non-login specs |
| CSV/XLSX data-driven specs | P2 | Example specs using `csv-parse` and `xlsx` |
| `CONTRIBUTING.md` | P2 | Contributor onboarding |
| Docker CI image | P2 | Runnable test container |
| Modules layer (optional) | P3 | Extract multi-page flows from specs if complexity grows |
| GraphQL API client | P3 | Extend `src/api/` pattern |

### Phase 3 — Enterprise (Future)

- Parallel shard strategy for large suites
- Test management integration (TestRail, Zephyr, Xray)
- Visual regression (Percy / Playwright snapshots)
- Performance timing assertions
- Multi-tenant env matrix in CI

---

## 7. File Inventory

```
AdvancePlaywrightFramework1x/
├── src/
│   ├── api/
│   │   └── BookingApi.ts              # Restful Booker typed client
│   ├── config/
│   │   └── credentials.ts             # TTACart login from .env
│   ├── fixtures/
│   │   ├── test-base.ts               # UI Page Object fixtures
│   │   └── booker.fixture.ts          # API fixtures
│   ├── pages/
│   │   ├── BasePage.ts
│   │   ├── LoginPage.ts
│   │   ├── InventoryPage.ts
│   │   ├── ItemDetailPage.ts
│   │   ├── CartPage.ts
│   │   ├── CheckoutStepOnePage.ts
│   │   ├── CheckoutStepTwoPage.ts
│   │   ├── CheckoutCompletePage.ts
│   │   └── index.ts
│   ├── testdata/
│   │   ├── booking.data.ts
│   │   └── schemas/create-booking.schema.json
│   ├── tests/
│   │   ├── e2e/e2e-checkout.spec.ts
│   │   └── apiTests/
│   │       ├── 01_restfulbooker_raw/
│   │       ├── 02_restfulbooker_apiHelper/
│   │       ├── 03_restfulbooker_fixture_e2e/
│   │       ├── 04_jsonpath_plus/
│   │       └── 05_ajv_schema/
│   └── utils/
│       ├── logger.ts
│       ├── UtilElementLocator.ts
│       ├── DataGenerator.ts
│       ├── ApiHelper.ts
│       ├── schemaValidator.ts
│       ├── visualStep.ts
│       └── CustomReporter.ts
├── docs/
│   ├── architecture.md
│   ├── Implementationplan.md          # This file
│   ├── Userguide.md
│   ├── phase1/prompts.md
│   └── ttacart-pom-creator/SKILL.md
├── rules/
│   ├── README.md
│   └── test-quality-checks.md
├── playwright.config.ts
├── tsconfig.json
├── package.json
└── .env.example
```

---

## 8. Dependencies

### Runtime tooling (devDependencies)

| Package | Version | Role |
|---------|---------|------|
| `@playwright/test` | ^1.60 | Test runner, browser automation, API context |
| `typescript` (via tsc) | — | Strict type checking |
| `winston` | ^3.19 | Structured logging |
| `@faker-js/faker` | ^8.4.1 | Test data (CommonJS-compatible v8) |
| `dotenv` | ^17.4 | `.env` loading |
| `ajv` + `ajv-formats` | ^8 / ^3 | JSON Schema validation |
| `jsonpath-plus` | ^10.4 | JSONPath queries |
| `csv-parse` | ^6.2 | CSV data-driven tests |
| `xlsx` | ^0.18.5 | Spreadsheet test data |
| `allure-playwright` | ^3.9 | Allure reporting |
| `eslint` + `prettier` | ^9 / ^3 | Lint and format |

### Module system

- **CommonJS** — no `"type": "module"` in `package.json`
- `tsconfig`: `module: Node16`, `moduleResolution: Node16`
- Extensionless imports (no `.js` suffix required)

---

## 9. Quality Gates

### Mandatory after any change under `src/tests/**`

```bash
npm run typecheck   # exit 0
npm run lint        # exit 0
```

### Recommended before PR

```bash
npm run format:check
npx playwright test path/to/changed.spec.ts --project=chromium  # UI
npx playwright test path/to/changed.spec.ts --project=api       # API
```

### Test conventions (enforced by review + agent rules)

- Tag every test: `@p0`, `@p1`, `@e2e`, `@smoke`, or `@lor`
- No `test.only` / `test.skip` without ticket reference
- Page Object Model — no raw selectors in specs
- `logger` from `@utils/logger` — no `console.log`

---

## 10. CI/CD Plan

### Current pipeline (`.github/workflows/playwright.yml`)

| Step | Action |
|------|--------|
| Trigger | Push/PR to `main` or `master` |
| Setup | Node LTS, `npm ci`, `npx playwright install --with-deps` |
| Run | `npx playwright test` |
| Artifacts | Upload `playwright-report/` (30-day retention) |

### CI-aware Playwright settings

| Setting | Local | CI (`CI=true`) |
|---------|-------|----------------|
| `retries` | 0 | 2 |
| `workers` | auto (CPU/2) | 4 |
| `forbidOnly` | false | true |

### Recommended CI enhancements (Phase 2)

1. Add `npm run typecheck && npm run lint` as explicit CI steps
2. Upload `tta-report/`, `test-results/`, and failure screenshots/videos
3. Matrix strategy: `api` + `chromium` as separate jobs
4. Allure report generation and artifact upload
5. `test:report:ci` for hosted HTML report on port 9323

---

## 11. Known Gaps & Future Work

| Gap | Impact | Mitigation |
|-----|--------|------------|
| No `src/modules/` layer | Flow logic in specs/POMs | Acceptable for 1.x; add modules if flows exceed ~10 steps |
| Credentials fall back to empty strings | Login fails without `.env` | Copy `.env.example` → `.env` in onboarding docs |
| Firefox/WebKit disabled | Single-browser UI coverage | Enable projects when cross-browser needed |
| `xlsx` npm vuln (0.18.5) | Security scan noise | Pin SheetJS CDN build per `docs/phase1/prompts.md` |
| No pre-auth fixture | Repeated login in every UI spec | Phase 2: `storageState` fixture |
| API tests hit public Heroku app | Flaky if service down | Mock server or self-hosted Booker in CI |

---

## 12. Verification Checklist

Use this checklist before marking any implementation milestone complete.

### Environment

- [ ] Node 18+ installed
- [ ] `npm install` succeeds
- [ ] `npx playwright install --with-deps` succeeds
- [ ] `.env` created from `.env.example`

### Static analysis

- [ ] `npm run typecheck` — exit 0
- [ ] `npm run lint` — exit 0
- [ ] `npm run format:check` — exit 0 (recommended)

### Test execution

- [ ] `npm test` — all projects green
- [ ] `npm run test:chromium` — UI specs pass
- [ ] `npx playwright test --project=api` — API specs pass
- [ ] `npm run test:p0` — critical tests pass
- [ ] `npm run test:e2e` — E2E tag filter works

### Reporting

- [ ] `tta-report/report_*.html` generated with step logs
- [ ] `playwright-report/` opens via `npm run test:report`
- [ ] `npm run test:allure` generates Allure HTML (requires Allure CLI)

### Code review (new Page Object)

- [ ] Extends `BasePage`
- [ ] Locators are `private readonly`
- [ ] No business flow logic beyond single-page actions
- [ ] Registered in `src/pages/index.ts` and `test-base.ts` fixture if used in specs
- [ ] `npm run typecheck && npm run lint` pass

### Code review (new test)

- [ ] Tagged (`@p0` / `@p1` / `@e2e` / `@smoke` / `@lor`)
- [ ] Uses fixtures, not inline `new Page(page)`
- [ ] Uses `test.step()` or `visualStep()`
- [ ] Uses `createLogger()` for report-visible logs
- [ ] No raw `page.locator()` in spec body

---

## Related documents

| Document | Purpose |
|----------|---------|
| [Userguide.md](./Userguide.md) | Day-to-day usage for testers and developers |
| [architecture.md](./architecture.md) | Original build specification |
| [phase1/prompts.md](./phase1/prompts.md) | Phase 1 conversation replay log |
| [../README.md](../README.md) | Project overview and feature reference |
| [../rules/test-quality-checks.md](../rules/test-quality-checks.md) | Mandatory quality gates |

---

*Implementation plan maintained by The Testing Academy. Update this file when phases complete or architecture decisions change.*
