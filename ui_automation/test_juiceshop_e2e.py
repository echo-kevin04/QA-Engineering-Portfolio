"""Playwright + POM end-to-end UI tests for OWASP Juice Shop."""

from __future__ import annotations

import uuid

import pytest
import requests

from ui_automation.conftest import BASE_URL, EVIDENCE_DIR
from ui_automation.pages.basket_page import BasketPage
from ui_automation.pages.home_page import HomePage
from ui_automation.pages.login_page import LoginPage


@pytest.mark.ui
def test_e2e_storefront_loads_and_search(page) -> None:
    home = HomePage(page, BASE_URL)
    home.open()
    page.wait_for_selector("mat-card", timeout=15000)
    assert home.product_card_count() >= 5
    page.screenshot(path=str(EVIDENCE_DIR / "juiceshop_home.png"))

    home.search("Apple")
    assert home.product_card_count() >= 1
    assert "Apple" in (page.locator("body").inner_text())
    page.screenshot(path=str(EVIDENCE_DIR / "juiceshop_search.png"))


@pytest.mark.ui
def test_e2e_invalid_login_shows_error(page) -> None:
    login = LoginPage(page, BASE_URL)
    login.open()
    login.login("invalid_qa_user@example.com", "WrongPass123")
    err = login.error_message()
    assert "Invalid" in err or "email" in err.lower() or "password" in err.lower()


@pytest.mark.ui
def test_e2e_register_login_add_to_basket(page) -> None:
    email = f"ui_e2e_{uuid.uuid4().hex[:8]}@portfolio.test"
    password = "UiStrong!2027"
    r = requests.post(f"{BASE_URL}/api/Users", json={"email": email, "password": password}, timeout=10)
    assert r.status_code == 201

    login = LoginPage(page, BASE_URL)
    login.open()
    login.login(email, password)
    page.wait_for_url("**/search**", timeout=10000)

    home = HomePage(page, BASE_URL)
    home.dismiss_overlays()
    page.wait_for_selector("mat-card", timeout=15000)
    home.add_first_product_to_basket()
    badge = home.basket_badge_text()
    assert badge in ("1", "2", "3") or badge.isdigit()

    basket = BasketPage(page, BASE_URL)
    basket.open()
    assert basket.row_count() >= 1
    page.screenshot(path=str(EVIDENCE_DIR / "juiceshop_basket.png"))
