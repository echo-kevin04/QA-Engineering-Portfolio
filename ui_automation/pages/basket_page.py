"""Page Object Model for OWASP Juice Shop shopping basket."""

from __future__ import annotations

from playwright.sync_api import Page


class BasketPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

    def open(self) -> None:
        self.page.goto(f"{self.base_url}/#/basket", wait_until="domcontentloaded", timeout=20000)
        self.page.wait_for_timeout(700)

    def row_count(self) -> int:
        return self.page.locator("mat-row").count()
