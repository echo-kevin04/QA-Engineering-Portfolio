"""Page Object Model for OWASP Juice Shop login page."""

from __future__ import annotations

from playwright.sync_api import Page


class LoginPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

    def open(self) -> None:
        self.page.goto(f"{self.base_url}/#/login", wait_until="domcontentloaded", timeout=20000)
        self.page.wait_for_timeout(500)
        for selector in ('button[aria-label="Close Welcome Banner"]', 'a[aria-label="dismiss cookie message"]'):
            try:
                loc = self.page.locator(selector).first
                if loc.is_visible(timeout=1200):
                    loc.click()
            except Exception:
                pass

    def login(self, email: str, password: str) -> None:
        self.page.locator("#email").fill(email)
        self.page.locator("#password").fill(password)
        self.page.locator("#loginButton").click()
        self.page.wait_for_timeout(800)

    def error_message(self) -> str:
        loc = self.page.locator(".error").first
        try:
            return (loc.text_content(timeout=3000) or "").strip()
        except Exception:
            return ""
