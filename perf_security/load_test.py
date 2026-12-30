"""Multi-threaded HTTP load benchmark for Juice Shop and Restful-Booker."""

from __future__ import annotations

import json
import math
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List

import requests

BOOKER_BASE = os.environ.get("BOOKER_BASE_URL", "http://127.0.0.1:3001").rstrip("/")
JUICE_BASE = os.environ.get("JUICESHOP_BASE_URL", "http://127.0.0.1:3000").rstrip("/")
OUT_JSON = Path(__file__).resolve().parent / "load_results.json"


def percentile(values: List[float], pct: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    idx = min(len(s) - 1, max(0, math.ceil(len(s) * pct / 100.0) - 1))
    return round(s[idx], 2)


def run_benchmark(name: str, url: str, total_requests: int = 120, concurrency: int = 12) -> Dict:
    latencies: List[float] = []
    ok = 0
    errors = 0

    def hit(_: int):
        t0 = time.perf_counter()
        try:
            r = requests.get(url, timeout=8)
            ms = (time.perf_counter() - t0) * 1000
            return (200 <= r.status_code < 400), ms
        except Exception:
            return False, (time.perf_counter() - t0) * 1000

    wall_t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        futs = [ex.submit(hit, i) for i in range(total_requests)]
        for f in as_completed(futs):
            success, ms = f.result()
            latencies.append(ms)
            if success:
                ok += 1
            else:
                errors += 1
    wall_s = max(0.001, time.perf_counter() - wall_t0)

    return {
        "name": name,
        "url": url,
        "concurrency": concurrency,
        "total_requests": total_requests,
        "success_count": ok,
        "error_count": errors,
        "error_rate_pct": round((errors / total_requests) * 100, 2),
        "wall_time_s": round(wall_s, 3),
        "qps": round(total_requests / wall_s, 2),
        "min_ms": round(min(latencies), 2),
        "p50_ms": percentile(latencies, 50),
        "p95_ms": percentile(latencies, 95),
        "p99_ms": percentile(latencies, 99),
        "max_ms": round(max(latencies), 2),
    }


def main() -> None:
    targets = [
        ("Restful-Booker GET /ping", f"{BOOKER_BASE}/ping", 120, 12),
        ("Restful-Booker GET /booking", f"{BOOKER_BASE}/booking", 120, 12),
        ("Juice Shop GET /rest/products/search?q=apple", f"{JUICE_BASE}/rest/products/search?q=apple", 120, 12),
        ("Juice Shop GET /rest/admin/application-version", f"{JUICE_BASE}/rest/admin/application-version", 120, 12),
    ]
    results = [run_benchmark(*t) for t in targets]
    OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
    for r in results:
        print(
            f"{r['name']}: reqs={r['total_requests']} err={r['error_rate_pct']}% "
            f"QPS={r['qps']} p50={r['p50_ms']}ms p95={r['p95_ms']}ms p99={r['p99_ms']}ms"
        )


if __name__ == "__main__":
    main()
