# -*- coding: utf-8 -*-
"""Tiny benchmark: pure compose throughput (no network, no model)."""
from __future__ import annotations

import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import composer  # noqa: E402


def main() -> int:
    s = composer.load_schema()
    v = composer.default_values(s)
    v["content"] = "雨夜，天台。她攥着那封信，转身要走；他追上去，在楼梯口拉住她的手。"
    v["tier"] = "live"
    v["shots"] = 6
    n = 2000
    marks = []
    t0 = time.perf_counter()
    for i in range(n):
        a = time.perf_counter()
        out = composer.compose(v, s)
        marks.append((time.perf_counter() - a) * 1000)
    total = time.perf_counter() - t0
    print(f"iterations: {n}")
    print(f"total: {total * 1000:.1f} ms")
    print(f"avg: {total / n * 1000:.3f} ms/brief")
    print(f"p50: {statistics.median(marks):.3f} ms")
    print(f"p95: {sorted(marks)[int(n * 0.95) - 1]:.3f} ms")
    print(f"throughput: {n / total:,.0f} brief/s")
    print(f"charCount: {out['charCount']}, score: {out['score']}")
    print(f"combinations: {composer.combination_count(s):,}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
