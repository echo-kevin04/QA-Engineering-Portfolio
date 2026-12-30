# 05. Verified Defect Report Log (Blind Discovery)

All defects below were discovered blindly via live black-box testing and verified reproducibly with exact HTTP transcripts.

---

## Target A — OWASP Juice Shop v20.5.0

### BUG-JS-001 · SQL Injection Authentication Bypass on Login (`S1 Critical / P0`)
- **Endpoint**: `POST /rest/user/login`
- **Payload**: `{"email": "' OR 1=1--", "password": "x"}`
- **Expected**: `HTTP 401 Unauthorized`
- **Actual**: `HTTP 200 OK` issuing a valid RS256 admin JWT token (`role: admin`, email `admin@juice-sh.op`).
- **Fix Recommendation**: Use parameterized queries / ORM bindings and never concatenate raw email strings into SQL.

### BUG-JS-002 · SQL Injection & Raw `SQLITE_ERROR` Disclosure (`S1 Critical / P0`)
- **Endpoint**: `GET /rest/products/search?q='))`
- **Expected**: `HTTP 200` returning empty list with sanitized query handling.
- **Actual**: `HTTP 500 Internal Server Error` with HTML body exposing `<title>Error: SQLITE_ERROR: near &quot;)&quot;: syntax error</title>`.
- **Fix Recommendation**: Parameterize search queries and suppress raw DB error details in global exception handlers.

### BUG-JS-003 · Privilege Escalation via Mass Assignment (`S1 Critical / P0`)
- **Endpoint**: `POST /api/Users`
- **Payload**: `{"email": "qa_role_probe@test.local", "password": "Password123!", "role": "admin"}`
- **Expected**: Server ignores client-supplied `role` and assigns `customer`.
- **Actual**: `HTTP 201 Created` returning `"role": "admin"`.
- **Fix Recommendation**: Whitelist allowed registration fields using a strict request DTO schema.

### BUG-JS-004 · Broken Object Level Authorization / IDOR on Basket (`S2 High / P1`)
- **Endpoint**: `GET /rest/basket/7` (called with User A JWT owning basket `6`)
- **Expected**: `HTTP 401` or `403 Forbidden`.
- **Actual**: `HTTP 200 OK` returning User B's basket (`"UserId": 27`).
- **Fix Recommendation**: Verify `basket.UserId === req.user.id` on every basket read/write endpoint.

### BUG-JS-005 · Negative Quantity Accepted in Basket (`S2 High / P1`)
- **Endpoint**: `POST /api/BasketItems/`
- **Payload**: `{"ProductId": 1, "BasketId": "6", "quantity": -5}`
- **Expected**: `HTTP 400` or `422`.
- **Actual**: `HTTP 200 OK` persisting `"quantity": -5`.
- **Fix Recommendation**: Enforce `quantity >= 1` integer validation on the server.

### BUG-JS-006 · Public Directory Listing & Runtime Config Exposure (`S2 High / P1`)
- **Endpoints**: `GET /ftp` (`HTTP 200`), `GET /rest/admin/application-configuration` (`HTTP 200`)
- **Expected**: Authentication / authorization required or directory indexing disabled.
- **Actual**: Publicly accessible without credentials.

### BUG-JS-007 · Weak Password Policy Accepted (`S3 Medium / P2`)
- **Endpoint**: `POST /api/Users` with `"password": "a"`
- **Expected**: `HTTP 400` rejecting passwords shorter than minimum policy length.
- **Actual**: `HTTP 201 Created`.

### BUG-JS-008 · Wildcard CORS, Missing CSP, and HTML Error on JSON API (`S3 Medium / P2`)
- **Evidence**: `Access-Control-Allow-Origin: *`, `Content-Security-Policy` missing on `GET /`; unauthenticated `GET /api/Users` returns HTML error page instead of JSON `401`.

---

## Target B — Restful-Booker

### BUG-RB-001 · Negative `totalprice` & Inverted Dates Accepted (`S2 High / P1`)
- **Endpoint**: `POST /booking`
- **Payload**: `{"firstname":"QA","lastname":"Probe","totalprice":-500,"depositpaid":true,"bookingdates":{"checkin":"2026-12-30","checkout":"2026-12-01"}}`
- **Expected**: `HTTP 400 Bad Request`.
- **Actual**: `HTTP 200 OK`, booking persisted.

### BUG-RB-002 · Missing Mandatory Fields Trigger HTTP 500 (`S2 High / P1`)
- **Endpoint**: `POST /booking` with `{"firstname": "OnlyFirst"}`
- **Expected**: `HTTP 400 Bad Request` listing missing fields.
- **Actual**: `HTTP 500 Internal Server Error`.

### BUG-RB-003 · Invalid Date Filter Triggers HTTP 500 (`S2 High / P1`)
- **Endpoint**: `GET /booking?checkin=not-a-date`
- **Expected**: `HTTP 400 Bad Request`.
- **Actual**: `HTTP 500 Internal Server Error`.

### BUG-RB-004 · Invalid Auth Credentials Return HTTP 200 (`S3 Medium / P2`)
- **Endpoint**: `POST /auth` with wrong password
- **Expected**: `HTTP 401 Unauthorized`.
- **Actual**: `HTTP 200 OK` with `{"reason":"Bad credentials"}`.

### BUG-RB-005 · Non-Standard Content Negotiation & DELETE Status (`S3 Medium / P2`)
- **Evidence**: `GET /booking` with `Accept: application/xml` still returns `200 application/json`; `DELETE /booking/:id` returns `201 Created` instead of `200 OK` or `204 No Content`.

---

## UI E2E Evidence Screenshots

| Juice Shop Basket E2E Flow | Juice Shop Storefront Discovery (Post-Security-Scan) |
| :---: | :---: |
| ![Juice Shop Basket](../evidence/juiceshop_basket.png) | ![Juice Shop Home](../evidence/juiceshop_home.png) |
