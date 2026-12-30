"""Playwright fixtures for Juice Shop POM E2E tests."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

BASE_URL = os.environ.get("JUICESHOP_BASE_URL", "http://127.0.0.1:3000").rstrip("/")
EVIDENCE_DIR = Path(__file__).resolve().parent.parent / "docs" / "evidence"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as pw:
        last_err = None
        for opts in (
            {"headless": True},
            {"channel": "chrome", "headless": True},
            {"channel": "msedge", "headless": True},
        ):
            try:
                b = pw.chromium.launch(**opts)
                yield b
                b.close()
                return
            except Exception as exc:
                last_err = exc
        raise RuntimeError(f"Could not launch Chromium/Chrome/Edge: {last_err}")


@pytest.fixture()
def page(browser, request):
    context = browser.new_context(viewport={"width": 1360, "height": 840})
    pg = context.new_page()
    yield pg
    rep = getattr(request.node, "rep_call", None)
    if rep and rep.failed:
        safe = "".join(c if c.isalnum() or c in "_-" else "_" for c in request.node.name)
        pg.screenshot(path=str(EVIDENCE_DIR / f"FAIL_{safe}.png"))
    context.close()


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
