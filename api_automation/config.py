"""Shared target configuration for API and security suites."""

import os

BOOKER_BASE_URL = os.environ.get("BOOKER_BASE_URL", "http://127.0.0.1:3001").rstrip("/")
JUICESHOP_BASE_URL = os.environ.get("JUICESHOP_BASE_URL", "http://127.0.0.1:3000").rstrip("/")
DEFAULT_TIMEOUT = 10
