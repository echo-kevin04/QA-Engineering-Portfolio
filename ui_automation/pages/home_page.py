"""Page Object Model for OWASP Juice Shop storefront home."""

from __future__ import annotations

from playwright.sync_api import Page


class HomePage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

    def open(self) -> None:
        self.page.goto(self.base_url, wait_until="domcontentloaded", timeout=20000)
        self.dismiss_overlays()

    def dismiss_overlays(self) -> None:
        for selector in (
            'button[aria-label="Close Welcome Banner"]',
            'a[aria-label="dismiss cookie message"]',
            'button:has-text("Dismiss")',
            'button:has-text("Me want it!")',
        ):
            loc = self.page.locator(selector).first
            try:
                if loc.is_visible(timeout=1800):
                    loc.click()
            except Exception:
                pass

    def search(self, query: str) -> None:
        self.dismiss_overlays()
        search_btn = self.page.locator("#searchQuery").first
        search_btn.click()
        inp = self.page.locator("#mat-input-1, input[type='text'][aria-label*='search'], #searchQuery input").first
        inp.fill(query)
        inp.press("Enter")
        self.page.wait_for_timeout(800)

    def product_card_count(self) -> int:
        return self.page.locator("mat-card").count()

    def add_first_product_to_basket(self) -> None:
        btn = self.page.locator('button[aria-label="Add to Basket"], button:has-text("Add to Basket")').first
        btn.click()
        self.page.wait_for_timeout(600)

    def basket_badge_text(self) -> str:
        loc = self.page.locator('button[aria-label="Show the shopping cart"] .warn-notification, button[routerlink="/basket"] span.warn-notification').first
        try:
            return (loc.text_content(timeout=3000) or "").strip()
        except Exception:
            return "0"
