"""Data-driven Pytest + Requests API & security verification suite for OWASP Juice Shop."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

import pytest
import requests

from api_automation.config import DEFAULT_TIMEOUT, JUICESHOP_BASE_URL

CASES = json.loads((Path(__file__).parent / "data" / "juiceshop_api_cases.json").read_text(encoding="utf-8"))


def _register_and_login(prefix: str = "qa") -> tuple[str, int, str]:
    email = f"{prefix}_{uuid.uuid4().hex[:8]}@portfolio.test"
    password = "StrongPass!2027"
    reg = requests.post(
        f"{JUICESHOP_BASE_URL}/api/Users",
        json={"email": email, "password": password},
        timeout=DEFAULT_TIMEOUT,
    )
    assert reg.status_code == 201
    login = requests.post(
        f"{JUICESHOP_BASE_URL}/rest/user/login",
        json={"email": email, "password": password},
        timeout=DEFAULT_TIMEOUT,
    )
    assert login.status_code == 200
    auth = login.json()["authentication"]
    return auth["token"], int(auth["bid"]), email


@pytest.mark.smoke
@pytest.mark.api
def test_js_application_version() -> None:
    resp = requests.get(f"{JUICESHOP_BASE_URL}/rest/admin/application-version", timeout=DEFAULT_TIMEOUT)
    assert resp.status_code == 200
    assert "version" in resp.json()


@pytest.mark.api
@pytest.mark.parametrize("case", CASES["search_queries"], ids=lambda c: c["id"])
def test_js_product_search(case: dict) -> None:
    resp = requests.get(
        f"{JUICESHOP_BASE_URL}/rest/products/search",
        params={"q": case["query"]},
        timeout=DEFAULT_TIMEOUT,
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert isinstance(data, list)
    if case["expect_non_empty"]:
        assert len(data) > 0
    else:
        assert len(data) == 0


@pytest.mark.api
def test_js_invalid_login_rejected() -> None:
    resp = requests.post(
        f"{JUICESHOP_BASE_URL}/rest/user/login",
        json={"email": "nonexistent_qa@example.com", "password": "wrong"},
        timeout=DEFAULT_TIMEOUT,
    )
    assert resp.status_code == 401


@pytest.mark.api
def test_js_register_login_and_basket_crud() -> None:
    token, bid, _ = _register_and_login("basket")
    headers = {"Authorization": f"Bearer {token}"}

    add = requests.post(
        f"{JUICESHOP_BASE_URL}/api/BasketItems/",
        headers=headers,
        json={"ProductId": 1, "BasketId": str(bid), "quantity": 2},
        timeout=DEFAULT_TIMEOUT,
    )
    assert add.status_code == 200
    item_id = add.json()["data"]["id"]

    read = requests.get(f"{JUICESHOP_BASE_URL}/rest/basket/{bid}", headers=headers, timeout=DEFAULT_TIMEOUT)
    assert read.status_code == 200
    products = read.json()["data"]["Products"]
    assert any(p["id"] == 1 for p in products)

    upd = requests.put(
        f"{JUICESHOP_BASE_URL}/api/BasketItems/{item_id}",
        headers=headers,
        json={"quantity": 3},
        timeout=DEFAULT_TIMEOUT,
    )
    assert upd.status_code == 200

    dele = requests.delete(f"{JUICESHOP_BASE_URL}/api/BasketItems/{item_id}", headers=headers, timeout=DEFAULT_TIMEOUT)
    assert dele.status_code == 200


@pytest.mark.security
@pytest.mark.xfail(reason="BUG-JS-001: SQL Injection on POST /rest/user/login grants admin JWT")
def test_js_login_blocks_sqli() -> None:
    resp = requests.post(
        f"{JUICESHOP_BASE_URL}/rest/user/login",
        json={"email": "' OR 1=1--", "password": "x"},
        timeout=DEFAULT_TIMEOUT,
    )
    assert resp.status_code == 401


@pytest.mark.security
@pytest.mark.xfail(reason="BUG-JS-002: SQLite syntax error disclosed on GET /rest/products/search?q='))")
def test_js_search_sanitizes_sql_metacharacters() -> None:
    resp = requests.get(f"{JUICESHOP_BASE_URL}/rest/products/search", params={"q": "'))"}, timeout=DEFAULT_TIMEOUT)
    assert resp.status_code == 200
    assert "SQLITE_ERROR" not in resp.text


@pytest.mark.security
@pytest.mark.xfail(reason="BUG-JS-003: Mass assignment on POST /api/Users accepts role=admin")
def test_js_registration_blocks_admin_role_injection() -> None:
    email = f"mass_{uuid.uuid4().hex[:8]}@portfolio.test"
    resp = requests.post(
        f"{JUICESHOP_BASE_URL}/api/Users",
        json={"email": email, "password": "Password123!", "role": "admin"},
        timeout=DEFAULT_TIMEOUT,
    )
    role = resp.json().get("data", {}).get("role")
    assert role != "admin"


@pytest.mark.security
@pytest.mark.xfail(reason="BUG-JS-004: IDOR allows User A to read User B's basket via GET /rest/basket/:id")
def test_js_basket_prevents_cross_user_idor() -> None:
    t1, _, _ = _register_and_login("idorA")
    _, b2, _ = _register_and_login("idorB")
    resp = requests.get(
        f"{JUICESHOP_BASE_URL}/rest/basket/{b2}",
        headers={"Authorization": f"Bearer {t1}"},
        timeout=DEFAULT_TIMEOUT,
    )
    assert resp.status_code in (401, 403)


@pytest.mark.security
@pytest.mark.xfail(reason="BUG-JS-005: Negative quantity accepted on POST /api/BasketItems/")
def test_js_basket_rejects_negative_quantity() -> None:
    t1, b1, _ = _register_and_login("negqty")
    resp = requests.post(
        f"{JUICESHOP_BASE_URL}/api/BasketItems/",
        headers={"Authorization": f"Bearer {t1}"},
        json={"ProductId": 1, "BasketId": str(b1), "quantity": -5},
        timeout=DEFAULT_TIMEOUT,
    )
    assert resp.status_code in (400, 422)


@pytest.mark.security
@pytest.mark.xfail(reason="BUG-JS-007: Single-character weak password accepted on POST /api/Users")
def test_js_registration_enforces_password_strength() -> None:
    email = f"weak_{uuid.uuid4().hex[:8]}@portfolio.test"
    resp = requests.post(
        f"{JUICESHOP_BASE_URL}/api/Users",
        json={"email": email, "password": "a"},
        timeout=DEFAULT_TIMEOUT,
    )
    assert resp.status_code in (400, 422)
