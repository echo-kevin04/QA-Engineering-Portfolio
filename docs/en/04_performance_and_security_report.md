# 04. Performance Load & OWASP Security Baseline Report

All numbers below were measured directly against local running instances via `perf_security/load_test.py` and `perf_security/security_baseline.py` (raw JSON: [load_results.json](../../perf_security/load_results.json) and [security_findings.json](../../perf_security/security_findings.json)).

## 1. Concurrent Load Benchmark (`12` Workers × `120` Requests)

| Endpoint | Error Rate | QPS | P50 (ms) | P95 (ms) | P99 (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Restful-Booker `GET /ping` | 0.0% | 631.30 | 15.45 | 29.44 | 39.90 |
| Restful-Booker `GET /booking` | 0.0% | 672.37 | 15.11 | 23.23 | 28.95 |
| Juice Shop `GET /rest/products/search?q=apple` | 0.0% | 22.91 | 529.26 | 654.23 | 681.15 |
| Juice Shop `GET /rest/admin/application-version` | 0.0% | 201.74 | 57.52 | 65.58 | 71.98 |

### Key Performance Observation
- `GET /rest/products/search?q=apple` exhibits `P95 = 654.23 ms` (`22.91 QPS`), roughly `10x` slower than the lightweight version endpoint (`65.58 ms`, `201.74 QPS`), indicating a clear optimization candidate (query indexing / response caching).
- Both targets returned `0.0%` HTTP error rates across all 480 total concurrent requests.

## 2. OWASP Baseline Security Audit (`9` Checks: `1 PASS`, `8 FAIL`)

| Status | Severity | Target | Check | Measured Evidence |
| :---: | :---: | :--- | :--- | :--- |
| FAIL | Critical | Juice Shop | Login SQL Injection Bypass | `HTTP 200; token_returned=True` |
| FAIL | Critical | Juice Shop | Search SQLite Error Disclosure | `HTTP 500; sqlite_error_leaked=True` |
| FAIL | Critical | Juice Shop | Mass Assignment Role Escalation | `POST /api/Users (role=admin) -> HTTP 201, assigned_role=admin` |
| FAIL | High | Juice Shop | Public Directory Listing (`/ftp`) | `GET /ftp -> HTTP 200` |
| FAIL | Medium | Juice Shop | CSP Header Present | `content-security-policy=MISSING` |
| FAIL | Medium | Juice Shop | Wildcard CORS Check | `access-control-allow-origin=*` |
| PASS | Low | Juice Shop | `X-Content-Type-Options: nosniff` | `x-content-type-options=nosniff` |
| FAIL | Low | Restful-Booker | `X-Powered-By` Hidden | `x-powered-by=Express` |
| FAIL | Low | Restful-Booker | `X-Content-Type-Options: nosniff` | `x-content-type-options=MISSING` |
