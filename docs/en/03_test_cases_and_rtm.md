# 03. Test Cases Summary & Requirements Traceability Matrix (RTM)

Full 39 bilingual test cases (ZenTao / MeterSphere compatible columns) are maintained in [test_cases_master.xlsx](../test_cases_master.xlsx) (`TestCases_EN` & `TestCases_ZH`).

## 1. Test Design Coverage by Technique

| Technique | Applied Scenarios | Example Case IDs |
| :--- | :--- | :--- |
| Smoke / Health | Live service readiness checks | `TC-RB-001`, `TC-JS-001` |
| Positive & State Transition | Full Booking CRUD, Register → Login → Basket CRUD, UI checkout basket | `TC-RB-006`, `TC-JS-006`, `TC-JS-019` |
| Equivalence Partitioning (EP) | Nonexistent product search, missing mandatory fields | `TC-JS-004`, `TC-RB-012` |
| Boundary Value Analysis (BVA) | Zero price, negative price, inverted dates, negative basket quantity, 1-char password | `TC-RB-007`, `TC-RB-011`, `TC-JS-011`, `TC-JS-013` |
| Negative / Error Handling | Invalid booking ID (404), malformed JSON (400), invalid date query, invalid login | `TC-RB-009`, `TC-RB-010`, `TC-RB-013`, `TC-JS-005` |
| Security & AuthZ | SQLi login bypass, SQL error leak, mass assignment, IDOR, `/ftp`, CORS, headers | `TC-JS-007`..`010`, `TC-JS-012`, `TC-JS-014`..`015`, `TC-RB-017`..`018` |
| Performance / Load | 12-worker concurrent HTTP benchmarks (120 reqs/endpoint) | `TC-RB-015`, `TC-RB-016`, `TC-JS-020`, `TC-JS-021` |

## 2. Requirements Traceability Matrix (RTM)

| Requirement Area | Linked Automated Test | Excel Case IDs | Live Execution Result |
| :--- | :--- | :--- | :--- |
| RB-Health & Auth | `test_rb_health_ping`, `test_rb_invalid_auth_returns_401` | `TC-RB-001..003` | 2 PASS / 1 XFAIL (`BUG-RB-004`) |
| RB-Booking CRUD | `test_rb_list_and_get_booking`, `test_rb_crud_full_lifecycle` | `TC-RB-004..008` | 5 PASS |
| RB-Validation & Contract | `test_rb_rejects_negative_price_and_inverted_dates`, `test_rb_missing_fields_returns_400`, `test_rb_invalid_date_filter_returns_400`, `test_rb_respects_accept_header` | `TC-RB-009..014` | 2 PASS / 4 XFAIL (`BUG-RB-001..003, 005`) |
| JS-Catalog & Search | `test_js_product_search`, `test_e2e_storefront_loads_and_search` | `TC-JS-002..004, 017` | 4 PASS |
| JS-Auth & Basket | `test_js_register_login_and_basket_crud`, `test_e2e_register_login_add_to_basket` | `TC-JS-005..006, 018..019` | 4 PASS |
| JS-Security & Validation | `test_js_login_blocks_sqli`, `test_js_search_sanitizes_sql_metacharacters`, `test_js_registration_blocks_admin_role_injection`, `test_js_basket_prevents_cross_user_idor`, `test_js_basket_rejects_negative_quantity`, `test_js_registration_enforces_password_strength` | `TC-JS-007..016` | 1 PASS / 6 XFAIL / 3 FAIL |
