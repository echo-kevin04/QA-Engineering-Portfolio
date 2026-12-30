# QA-Engineering-Portfolio — End-to-End Blind QA Campaign

[![Portfolio CI](https://github.com/echo-kevin04/QA-Engineering-Portfolio/actions/workflows/ci.yml/badge.svg)](https://github.com/echo-kevin04/QA-Engineering-Portfolio/actions/workflows/ci.yml)
![Pytest](https://img.shields.io/badge/Pytest-API%20%26%20UI%20Automation-0A9EDC)
![Playwright](https://img.shields.io/badge/Playwright-POM%20E2E-2EAD33)
![OWASP](https://img.shields.io/badge/Security-OWASP%20Baseline-DC2626)
![License: MIT](https://img.shields.io/badge/License-MIT-059669)

[English](README.md) · [简体中文](README_ZH.md)

---

## Overview

A complete, reproducible **blind black-box QA engineering portfolio** executed against two real open-source applications running locally — with **zero inspection of source code, solution guides, upstream issues, or official tests**:

- **Target A — `OWASP Juice Shop v20.5.0`** (Full-stack e-commerce web app & REST API)
- **Target B — `Restful-Booker`** (`mwinteringham/restful-booker`, hotel booking REST API)

## QA Workflow

```mermaid
flowchart LR
    A["Local Target Deployment (No Source Inspection)"] --> B["Blind Black-Box Discovery"]
    B --> C["Test Plan, Roles & RTM (docs/en & docs/zh)"]
    C --> D["39 Bilingual Test Cases (.xlsx)"]
    D --> E["API Suite (Pytest + Requests, Data-Driven)"]
    D --> F["UI E2E Suite (Playwright + POM)"]
    D --> G["12-Worker Load Test & OWASP Security Baseline"]
    E & F & G --> H["13 Verified Bugs & Go/No-Go Release Report"]
```

## Real Verified Execution Metrics

| Layer | Suite / Script | Live Result | Duration |
| :--- | :--- | :--- | :---: |
| API Automation | `python -m pytest api_automation/ -v` | `12 passed`, `11 xfailed` (real bugs), `0 failed` | `2.02s` |
| UI E2E (POM) | `python -m pytest ui_automation/ -v` | `3 passed`, `0 failed` | `11.69s` |
| Load Benchmark | `python perf_security/load_test.py` | `480` requests (`12` concurrent), `0.0%` errors | ~`7s` |
| Security Baseline | `python perf_security/security_baseline.py` | `9` checks: `1 PASS`, `8 FAIL` | ~`1s` |

## Highlighted Blind-Discovered Defects (13 Verified)

- **Juice Shop (`3 S1, 3 S2, 2 S3`)**: SQL injection admin login bypass (`BUG-JS-001`), raw `SQLITE_ERROR` disclosure (`BUG-JS-002`), mass-assignment `role=admin` escalation (`BUG-JS-003`), cross-user basket IDOR (`BUG-JS-004`), negative basket quantity (`BUG-JS-005`), public `/ftp` listing (`BUG-JS-006`).
- **Restful-Booker (`3 S2, 2 S3`)**: Negative price & inverted dates accepted (`BUG-RB-001`), two unhandled `HTTP 500` errors on missing fields & invalid date filter (`BUG-RB-002`, `BUG-RB-003`), `POST /auth` returns `200` on invalid credentials (`BUG-RB-004`).

## Deliverables & Documentation

| Deliverable | English | 简体中文 |
| :--- | :--- | :--- |
| Requirements & Test Plan | [01_requirements_and_test_plan.md](docs/en/01_requirements_and_test_plan.md) | [01_需求分析与测试计划.md](docs/zh/01_需求分析与测试计划.md) |
| Team Roles, RACI & Schedule | [02_team_roles_and_schedule.md](docs/en/02_team_roles_and_schedule.md) | [02_人员分工与测试排期表.md](docs/zh/02_人员分工与测试排期表.md) |
| Test Cases & RTM | [03_test_cases_and_rtm.md](docs/en/03_test_cases_and_rtm.md) | [03_测试用例与需求追踪矩阵.md](docs/zh/03_测试用例与需求追踪矩阵.md) |
| Load & Security Report | [04_performance_and_security_report.md](docs/en/04_performance_and_security_report.md) | [04_性能与安全基线测试报告.md](docs/zh/04_性能与安全基线测试报告.md) |
| Verified Bug Reports | [05_bug_reports.md](docs/en/05_bug_reports.md) | [05_真实缺陷报告清单.md](docs/zh/05_真实缺陷报告清单.md) |
| Executive Summary & Gate | [06_test_summary_report.md](docs/en/06_test_summary_report.md) | [06_测试总结与上线质量评估报告.md](docs/zh/06_测试总结与上线质量评估报告.md) |
| Master Excel Matrix (39 cases × 2 sheets) | [test_cases_master.xlsx](docs/test_cases_master.xlsx) | [test_cases_master.xlsx](docs/test_cases_master.xlsx) |

## Evidence Screenshots

| Juice Shop E2E Basket Flow | Juice Shop Discovery Capture |
| :---: | :---: |
| ![Juice Shop Basket](docs/evidence/juiceshop_basket.png) | ![Juice Shop Home](docs/evidence/juiceshop_home.png) |

## Running Locally

```bash
pip install -r requirements.txt
# Start targets on :3000 (Juice Shop) and :3001 (Restful-Booker), then:
PYTHONPATH=. pytest api_automation/ -v
PYTHONPATH=. pytest ui_automation/ -v
python perf_security/load_test.py
python perf_security/security_baseline.py
```
