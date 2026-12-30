"""Data-driven Pytest + Requests suite for Restful-Booker."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import requests

from api_automation.config import BOOKER_BASE_URL, DEFAULT_TIMEOUT

CASES = json.loads((Path(__file__).parent / "data" / "booker_cases.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def auth_token() -> str:
    resp = requests.post(
        f"{BOOKER_BASE_URL}/auth",
        json={"username": "admin", "password": "password123"},
        timeout=DEFAULT_TIMEOUT,
    )
    assert resp.status_code == 200
    token = resp.json().get("token")
    assert token
    return token


@pytest.mark.smoke
@pytest.mark.api
def test_rb_health_ping() -> None:
    resp = requests.get(f"{BOOKER_BASE_URL}/ping", timeout=DEFAULT_TIMEOUT)
    assert resp.status_code == 201
    assert "Created" in resp.text


@pytest.mark.api
def test_rb_list_and_get_booking() -> None:
    resp = requests.get(f"{BOOKER_BASE_URL}/booking", timeout=DEFAULT_TIMEOUT)
    assert resp.status_code == 200
    items = resp.json()
    assert isinstance(items, list) and len(items) > 0
    bid = items[0]["bookingid"]

    detail = requests.get(f"{BOOKER_BASE_URL}/booking/{bid}", timeout=DEFAULT_TIMEOUT)
    assert detail.status_code == 200
    data = detail.json()
    for field in ("firstname", "lastname", "totalprice", "depositpaid", "bookingdates"):
        assert field in data
    assert "checkin" in data["bookingdates"] and "checkout" in data["bookingdates"]


@pytest.mark.api
@pytest.mark.parametrize("case", CASES["valid_bookings"], ids=lambda c: c["id"])
def test_rb_crud_full_lifecycle(auth_token: str, case: dict) -> None:
    headers = {"Cookie": f"token={auth_token}"}
    # CREATE
    c_resp = requests.post(f"{BOOKER_BASE_URL}/booking", json=case["payload"], timeout=DEFAULT_TIMEOUT)
    assert c_resp.status_code == 200
    bid = c_resp.json()["bookingid"]
    assert isinstance(bid, int)

    # READ
    g_resp = requests.get(f"{BOOKER_BASE_URL}/booking/{bid}", timeout=DEFAULT_TIMEOUT)
    assert g_resp.status_code == 200
    assert g_resp.json()["firstname"] == case["payload"]["firstname"]

    # FULL UPDATE (PUT)
    updated = {**case["payload"], "firstname": "UpdatedName"}
    p_resp = requests.put(f"{BOOKER_BASE_URL}/booking/{bid}", json=updated, headers=headers, timeout=DEFAULT_TIMEOUT)
    assert p_resp.status_code == 200
    assert p_resp.json()["firstname"] == "UpdatedName"

    # PARTIAL UPDATE (PATCH)
    pa_resp = requests.patch(
        f"{BOOKER_BASE_URL}/booking/{bid}",
        json={"additionalneeds": "Late Checkout"},
        headers=headers,
        timeout=DEFAULT_TIMEOUT,
    )
    assert pa_resp.status_code == 200
    assert pa_resp.json()["additionalneeds"] == "Late Checkout"

    # DELETE
    d_resp = requests.delete(f"{BOOKER_BASE_URL}/booking/{bid}", headers=headers, timeout=DEFAULT_TIMEOUT)
    assert d_resp.status_code in (200, 201, 204)

    # Confirm deleted
    after = requests.get(f"{BOOKER_BASE_URL}/booking/{bid}", timeout=DEFAULT_TIMEOUT)
    assert after.status_code == 404


@pytest.mark.api
def test_rb_unauthorized_put_rejected() -> None:
    resp = requests.put(
        f"{BOOKER_BASE_URL}/booking/1",
        json={"firstname": "Hack"},
        timeout=DEFAULT_TIMEOUT,
    )
    assert resp.status_code == 403


@pytest.mark.api
def test_rb_not_found_and_malformed_json() -> None:
    r404 = requests.get(f"{BOOKER_BASE_URL}/booking/99999999", timeout=DEFAULT_TIMEOUT)
    assert r404.status_code == 404
    r400 = requests.post(
        f"{BOOKER_BASE_URL}/booking",
        data="{invalid-json",
        headers={"Content-Type": "application/json"},
        timeout=DEFAULT_TIMEOUT,
    )
    assert r400.status_code == 400


@pytest.mark.api
@pytest.mark.xfail(reason="BUG-RB-001: POST /booking accepts negative totalprice and inverted dates (checkout < checkin)")
def test_rb_rejects_negative_price_and_inverted_dates(auth_token: str) -> None:
    payload = CASES["invalid_boundary_cases"][0]["payload"]
    resp = requests.post(f"{BOOKER_BASE_URL}/booking", json=payload, timeout=DEFAULT_TIMEOUT)
    if resp.status_code == 200 and resp.json().get("bookingid"):
        bid = resp.json()["bookingid"]
        requests.delete(f"{BOOKER_BASE_URL}/booking/{bid}", headers={"Cookie": f"token={auth_token}"}, timeout=DEFAULT_TIMEOUT)
    assert resp.status_code == 400


@pytest.mark.api
@pytest.mark.xfail(reason="BUG-RB-002: Missing mandatory fields on POST /booking returns 500 instead of 400")
def test_rb_missing_fields_returns_400() -> None:
    payload = CASES["invalid_boundary_cases"][1]["payload"]
    resp = requests.post(f"{BOOKER_BASE_URL}/booking", json=payload, timeout=DEFAULT_TIMEOUT)
    assert resp.status_code == 400


@pytest.mark.api
@pytest.mark.xfail(reason="BUG-RB-003: Invalid date query param on GET /booking?checkin=not-a-date returns 500")
def test_rb_invalid_date_filter_returns_400() -> None:
    resp = requests.get(f"{BOOKER_BASE_URL}/booking?checkin=not-a-date", timeout=DEFAULT_TIMEOUT)
    assert resp.status_code == 400


@pytest.mark.api
@pytest.mark.xfail(reason="BUG-RB-004: POST /auth with bad credentials returns 200 instead of 401")
def test_rb_invalid_auth_returns_401() -> None:
    resp = requests.post(
        f"{BOOKER_BASE_URL}/auth",
        json={"username": "admin", "password": "wrongpassword"},
        timeout=DEFAULT_TIMEOUT,
    )
    assert resp.status_code == 401


@pytest.mark.api
@pytest.mark.xfail(reason="BUG-RB-005: GET /booking ignores Accept: application/xml and returns JSON 200 instead of XML or 406")
def test_rb_respects_accept_header() -> None:
    resp = requests.get(
        f"{BOOKER_BASE_URL}/booking",
        headers={"Accept": "application/xml"},
        timeout=DEFAULT_TIMEOUT,
    )
    assert resp.status_code == 406 or "xml" in resp.headers.get("Content-Type", "").lower()
