# 02. Team Roles, RACI Matrix & Test Schedule

> Note: This portfolio campaign was executed end-to-end by one engineer acting across the standard QA roles defined below to model a real Agile release team.

## 1. Role Allocation

| Role | Primary Responsibilities | Key Deliverables |
| :--- | :--- | :--- |
| QA Lead | Scope definition, risk prioritization, defect triage, Go/No-Go sign-off | Test Plan, Bug Triage, Test Summary Report |
| API Test Engineer | Contract verification, CRUD state-transition tests, data-driven fixtures | `api_automation/` (`pytest + requests`), JSON test fixtures |
| UI Automation Engineer | POM architecture, E2E user journeys, visual evidence capture | `ui_automation/` (`Playwright`), evidence screenshots |
| Performance & Security QA | Concurrent load benchmarking, OWASP baseline checks | `perf_security/`, JSON benchmark & finding outputs |

## 2. Two-Sprint Execution Schedule

| Phase | Duration | Activities | Exit Milestone |
| :--- | :--- | :--- | :--- |
| Sprint 1 · Day 1–2 | Exploration | Local deployment on D drive, blind black-box discovery | Confirmed endpoint inventory & initial bug hypotheses |
| Sprint 1 · Day 3–4 | Test Design | EP/BVA/state-transition design, RTM & Excel matrix | `docs/test_cases_master.xlsx` (39 cases × 2 languages) |
| Sprint 2 · Day 1–2 | Automation | Build `api_automation/`, `ui_automation/` POM, `perf_security/` | All suites runnable via CLI |
| Sprint 2 · Day 3 | Execution & Triage | Execute suites against live services, capture HTTP & PNG evidence | Verified pass/xfail/fail counts & load/security JSON |
| Sprint 2 · Day 4 | Reporting | Write bilingual QA reports & Go/No-Go assessment | Complete repository ready for review |

## 3. RACI Matrix

| Activity | QA Lead | API QA | UI Auto QA | Perf/Sec QA |
| :--- | :---: | :---: | :---: | :---: |
| Test Plan & Exit Gate | **A/R** | C | C | C |
| API Data-Driven Suite | A | **R** | I | C |
| Playwright POM Suite | A | I | **R** | I |
| Load & Security Baseline | A | C | I | **R** |
| Defect Reports & Summary | **A/R** | C | C | C |
