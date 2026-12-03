#!/usr/bin/env python3
"""Zero-dependency Perpetual Funding APR & DeFi Yield Radar (Aave / Morpho / Pendle).

Usage:
  python3 radar.py --once          # keyless sandbox snapshot
  API_HUB_KEY=... python3 radar.py # continuous polling with free key from https://openapihub.dev/get-key
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE_URL = os.environ.get("API_HUB_BASE_URL", "https://openapihub.dev").rstrip("/")
API_KEY = os.environ.get("API_HUB_KEY", "").strip()


def fetch_json(path: str) -> dict:
    headers = {"Accept": "application/json", "User-Agent": "openapihub-perp-funding-radar/0.2"}
    if API_KEY:
        headers["X-Hub-Key"] = API_KEY
    req = Request(f"{BASE_URL}{path}", headers=headers, method="GET")
    with urlopen(req, timeout=15) as resp:  # noqa: S310
        return json.loads(resp.read().decode("utf-8"))


def extract_rows(payload: object) -> list[dict]:
    if isinstance(payload, list):
        return [r for r in payload if isinstance(r, dict)]
    if isinstance(payload, dict):
        for key in ("data", "funding", "rates", "pools", "markets", "items"):
            val = payload.get(key)
            if isinstance(val, list):
                return [r for r in val if isinstance(r, dict)]
            if isinstance(val, dict):
                nested = extract_rows(val)
                if nested:
                    return nested
    return []


def render_radar(limit: int) -> None:
    funding_payload = fetch_json(f"/unified/perps/funding?limit={limit * 3}")
    yields_payload = fetch_json("/run/defillama/yields/pools")

    funding_rows = extract_rows(funding_payload)
    funding_rows.sort(
        key=lambda r: abs(float(r.get("apr_pct") or r.get("funding_apr") or r.get("apr") or 0)),
        reverse=True,
    )

    defi_rows = [
        r
        for r in extract_rows(yields_payload)
        if str(r.get("project") or "").lower() in {"aave-v3", "morpho-blue", "morpho-v1", "morpho", "pendle"}
        and float(r.get("tvlUsd") or 0) >= 1_000_000
    ]
    defi_rows.sort(key=lambda r: float(r.get("apy") or 0), reverse=True)

    print(f"\n=== OpenAPI Hub Funding & DeFi Yield Radar ({time.strftime('%H:%M:%S UTC', time.gmtime())}) ===")
    print("\n[Top Perpetual Funding APR (abs)]")
    for row in funding_rows[:limit]:
        sym = str(row.get("symbol") or row.get("base") or "?")[:18]
        venue = str(row.get("exchange") or row.get("venue") or "?")[:14]
        apr = float(row.get("apr_pct") or row.get("funding_apr") or row.get("apr") or 0)
        interval = row.get("funding_interval_hours")
        iv_str = f"{interval:g}h" if isinstance(interval, (int, float)) else "-"
        print(f"  {sym:<18} {venue:<14} {apr:+9.2f}% APR  ({iv_str})")

    print("\n[Top DeFi Yields — Aave / Morpho / Pendle (TVL >= $1M)]")
    for row in defi_rows[:limit]:
        proj = str(row.get("project") or "?")[:14]
        chain = str(row.get("chain") or "?")[:12]
        sym = str(row.get("symbol") or "?")[:20]
        apy = float(row.get("apy") or 0)
        tvl = float(row.get("tvlUsd") or 0) / 1_000_000
        print(f"  {proj:<14} {chain:<12} {sym:<20} {apy:6.2f}% APY  (${tvl:,.1f}M TVL)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Perpetual funding & DeFi yield radar via OpenAPI Hub.")
    parser.add_argument("--limit", type=int, default=8, help="Rows per section (default: 8)")
    parser.add_argument("--interval", type=float, default=30.0, help="Refresh seconds (default: 30)")
    parser.add_argument("--once", action="store_true", help="Fetch once and exit")
    args = parser.parse_args()

    try:
        while True:
            render_radar(args.limit)
            if args.once:
                return 0
            time.sleep(max(5.0, args.interval))
    except KeyboardInterrupt:
        return 0
    except HTTPError as exc:
        print(f"HTTP {exc.code}: {exc.reason} (get a free key at https://openapihub.dev/get-key)", file=sys.stderr)
        return 1
    except URLError as exc:
        print(f"Network error: {exc.reason}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
