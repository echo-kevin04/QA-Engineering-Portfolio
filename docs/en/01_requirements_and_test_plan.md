# 01. Requirements Inventory & Master Test Plan

## 1. Blind Testing Governance
- **Targets Under Test**:
  - **Target A**: `OWASP Juice Shop v20.5.0` (Full-stack e-commerce web app, `http://127.0.0.1:3000`, Node.js v26 runtime)
  - **Target B**: `Restful-Booker` (`mwinteringham/restful-booker`, REST booking API, `http://127.0.0.1:3001`, Node.js v26 runtime)
- **Strict Blind Rule**: No target source files, `SOLUTIONS.md`, official challenge definitions, GitHub Issues, or upstream test suites were inspected prior to or during test execution. All endpoints, behaviors, defects, and metrics were derived purely from live black-box observation and automated execution.

## 2. Functional & Interface Scope

| Target | Module | Observed Endpoints / Flows | Priority |
| :--- | :--- | :--- | :--- |
| Restful-Booker | Health | `GET /ping` | P0 |
| Restful-Booker | Authentication | `POST /auth` | P0 |
| Restful-Booker | Booking CRUD | `GET /booking`, `GET /booking/:id`, `POST /booking`, `PUT /booking/:id`, `PATCH /booking/:id`, `DELETE /booking/:id` | P0 |
| Restful-Booker | Filtering & Contract | `GET /booking?checkin=...`, `Accept: application/xml`, malformed JSON | P1/P2 |
| Juice Shop | Health & Config | `GET /rest/admin/application-version`, `GET /rest/admin/application-configuration`, `GET /ftp` | P0/P1 |
| Juice Shop | Catalog & Search | `GET /rest/products/search?q=...`, UI storefront search | P0 |
| Juice Shop | Auth & User | `POST /api/Users`, `POST /rest/user/login`, `GET /api/Users` | P0 |
| Juice Shop | Basket Lifecycle | `POST /api/BasketItems/`, `GET /rest/basket/:id`, `PUT /api/BasketItems/:id`, `DELETE /api/BasketItems/:id`, UI add-to-basket | P0 |

## 3. Test Strategy
1. **API Automation**: Data-driven `pytest + requests` covering positive CRUD, state transitions, equivalence partitioning, boundary value analysis, unauthorized access, and explicit `xfail` tracking for live defects.
2. **UI E2E Automation**: `Playwright` + Page Object Model (`HomePage`, `LoginPage`, `BasketPage`) with automated failure screenshots.
3. **Performance Baseline**: Multi-threaded HTTP load generator (`12` concurrent workers, `120` requests per endpoint) recording `QPS`, `error_rate`, `min/P50/P95/P99/max`.
4. **Security Baseline**: Black-box OWASP checks (SQLi auth bypass, SQL error disclosure, mass assignment, IDOR, public directory exposure, CORS, CSP, security headers).

## 4. Entry & Exit Criteria
- **Entry**: Both targets reachable locally (`200` on Juice Shop version endpoint, `201` on Restful-Booker `/ping`).
- **Exit / Release Quality Gate**: `0` open `S1` (Critical) defects, `0` open `S2` (High) defects, `100%` P0 smoke pass rate, and `< 1%` error rate under 12-worker load baseline.

## 5. Risks & Mitigations
- **Localhost Environment**: Measurements reflect single-host Windows execution (`127.0.0.1`), excluding WAN latency and TLS termination.
- **State Side Effects**: Dynamic unique emails and explicit `DELETE` cleanup are used where possible so test runs remain repeatable.
