# 06. Test Summary & Release Quality Gate Report

## 1. Execution Metrics Summary

| Test Layer | Command | Result | Duration |
| :--- | :--- | :--- | :---: |
| API Automation (`Restful-Booker` + `Juice Shop`) | `python -m pytest api_automation/ -v` | `12 passed`, `11 xfailed` (real bugs), `0 failed` | `2.02s` |
| UI E2E Automation (`Playwright` + POM) | `python -m pytest ui_automation/ -v` | `3 passed`, `0 failed` | `11.69s` |
| Concurrent Load Benchmark | `python perf_security/load_test.py` | `480` total requests, `0.0%` error rate | ~`7s` |
| OWASP Security Baseline | `python perf_security/security_baseline.py` | `9` checks: `1 PASS`, `8 FAIL` | ~`1s` |

## 2. Defect Distribution by Severity

| Target | S1 Critical (P0) | S2 High (P1) | S3 Medium (P2) | Total |
| :--- | :---: | :---: | :---: | :---: |
| OWASP Juice Shop v20.5.0 | 3 (`BUG-JS-001..003`) | 3 (`BUG-JS-004..006`) | 2 (`BUG-JS-007..008`) | **8** |
| Restful-Booker | 0 | 3 (`BUG-RB-001..003`) | 2 (`BUG-RB-004..005`) | **5** |
| **Total** | **3** | **6** | **4** | **13** |

## 3. Release Quality Gate Verdict

- **OWASP Juice Shop v20.5.0**: **NO-GO (FAIL)** — 3 open `S1` Critical security vulnerabilities (SQLi auth bypass, SQL error disclosure, admin role mass assignment) and 3 open `S2` High defects (IDOR, negative quantity, `/ftp` listing).
- **Restful-Booker**: **NO-GO (FAIL)** — 3 open `S2` High input validation & error-handling defects (`POST /booking` negative price/inverted dates, two unhandled `HTTP 500` paths).
