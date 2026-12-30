"""OWASP baseline security audit runner for Juice Shop and Restful-Booker."""

from __future__ import annotations

import json
import os
import uuid
from pathlib import Path
from typing import Any, Dict, List

import requests

BOOKER_BASE = os.environ.get("BOOKER_BASE_URL", "http://127.0.0.1:3001").rstrip("/")
JUICE_BASE = os.environ.get("JUICESHOP_BASE_URL", "http://127.0.0.1:3000").rstrip("/")
OUT_JSON = Path(__file__).resolve().parent / "security_findings.json"


def run_audit() -> Dict[str, Any]:
    findings: List[Dict[str, Any]] = []

    def add(target: str, check: str, status: str, severity: str, evidence: str) -> None:
        findings.append({
            "target": target,
            "check": check,
            "status": status,
            "severity": severity,
            "evidence": evidence,
        })

    # 1. Juice Shop HTTP headers & CORS
    r_home = requests.get(f"{JUICE_BASE}/", headers={"Origin": "https://untrusted.example"}, timeout=6)
    hdrs = {k.lower(): v for k, v in r_home.headers.items()}
    add(
        "Juice Shop",
        "CSP Header Present",
        "PASS" if "content-security-policy" in hdrs else "FAIL",
        "Medium",
        f"content-security-policy={hdrs.get('content-security-policy', 'MISSING')}",
    )
    add(
        "Juice Shop",
        "Wildcard CORS Check",
        "FAIL" if hdrs.get("access-control-allow-origin") == "*" else "PASS",
        "Medium",
        f"access-control-allow-origin={hdrs.get('access-control-allow-origin', 'NONE')}",
    )
    add(
        "Juice Shop",
        "X-Content-Type-Options nosniff",
        "PASS" if hdrs.get("x-content-type-options", "").lower() == "nosniff" else "FAIL",
        "Low",
        f"x-content-type-options={hdrs.get('x-content-type-options', 'MISSING')}",
    )

    # 2. Juice Shop SQLi Auth Bypass
    r_sqli = requests.post(
        f"{JUICE_BASE}/rest/user/login",
        json={"email": "' OR 1=1--", "password": "x"},
        timeout=6,
    )
    add(
        "Juice Shop",
        "Login SQL Injection Bypass",
        "FAIL" if r_sqli.status_code == 200 and "token" in r_sqli.text else "PASS",
        "Critical",
        f"HTTP {r_sqli.status_code}; token_returned={'token' in r_sqli.text}",
    )

    # 3. Juice Shop Search SQL error disclosure
    r_err = requests.get(f"{JUICE_BASE}/rest/products/search", params={"q": "'))"}, timeout=6)
    add(
        "Juice Shop",
        "Search SQLite Error Disclosure",
        "FAIL" if r_err.status_code == 500 and "SQLITE_ERROR" in r_err.text else "PASS",
        "Critical",
        f"HTTP {r_err.status_code}; sqlite_error_leaked={'SQLITE_ERROR' in r_err.text}",
    )

    # 4. Juice Shop Directory listing /ftp
    r_ftp = requests.get(f"{JUICE_BASE}/ftp", timeout=6)
    add(
        "Juice Shop",
        "Public Directory Listing (/ftp)",
        "FAIL" if r_ftp.status_code == 200 else "PASS",
        "High",
        f"GET /ftp -> HTTP {r_ftp.status_code}",
    )

    # 5. Juice Shop Mass Assignment
    r_ma = requests.post(
        f"{JUICE_BASE}/api/Users",
        json={"email": f"sec_{uuid.uuid4().hex[:6]}@test.local", "password": "Password123!", "role": "admin"},
        timeout=6,
    )
    role = r_ma.json().get("data", {}).get("role") if r_ma.status_code == 201 else None
    add(
        "Juice Shop",
        "Mass Assignment Role Escalation",
        "FAIL" if role == "admin" else "PASS",
        "Critical",
        f"POST /api/Users (role=admin) -> HTTP {r_ma.status_code}, assigned_role={role}",
    )

    # 6. Restful-Booker headers & auth check
    r_rb = requests.get(f"{BOOKER_BASE}/booking", timeout=6)
    rb_hdrs = {k.lower(): v for k, v in r_rb.headers.items()}
    add(
        "Restful-Booker",
        "X-Powered-By Fingerprinting Hidden",
        "FAIL" if "x-powered-by" in rb_hdrs else "PASS",
        "Low",
        f"x-powered-by={rb_hdrs.get('x-powered-by', 'HIDDEN')}",
    )
    add(
        "Restful-Booker",
        "X-Content-Type-Options nosniff",
        "PASS" if rb_hdrs.get("x-content-type-options", "").lower() == "nosniff" else "FAIL",
        "Low",
        f"x-content-type-options={rb_hdrs.get('x-content-type-options', 'MISSING')}",
    )

    summary = {
        "total": len(findings),
        "passed": sum(1 for f in findings if f["status"] == "PASS"),
        "failed": sum(1 for f in findings if f["status"] == "FAIL"),
    }
    payload = {"summary": summary, "findings": findings}
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"SECURITY_AUDIT: total={summary['total']} passed={summary['passed']} failed={summary['failed']}")
    for f in findings:
        print(f"  [{f['status']}] ({f['severity']}) {f['target']} - {f['check']}: {f['evidence']}")
    return payload


if __name__ == "__main__":
    run_audit()
