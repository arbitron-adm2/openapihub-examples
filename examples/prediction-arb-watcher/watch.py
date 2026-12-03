#!/usr/bin/env python3
"""Zero-dependency live Prediction Market Arb & DEX/CEX Spread watcher.

Usage:
  python3 watch.py --once          # keyless sandbox snapshot
  API_HUB_KEY=... python3 watch.py # continuous polling with free key from https://openapihub.dev/get-key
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
    headers = {"Accept": "application/json", "User-Agent": "openapihub-prediction-arb-watcher/0.2"}
    if API_KEY:
        headers["X-Hub-Key"] = API_KEY
    req = Request(f"{BASE_URL}{path}", headers=headers, method="GET")
    with urlopen(req, timeout=15) as resp:  # noqa: S310
        return json.loads(resp.read().decode("utf-8"))


def _format_event(row: dict) -> str:
    ev = row.get("event")
    if isinstance(ev, dict):
        canon = ev.get("canonical") or ev.get("participants")
        if isinstance(canon, list) and canon:
            label = " vs ".join(str(x) for x in canon)
            sport = ev.get("sport")
            return f"[{sport}] {label}" if sport else label
    return str(row.get("title") or row.get("market") or row.get("id") or "event")


def render_snapshot(limit: int) -> None:
    arbs_payload = fetch_json(f"/unified/predictions/arbs?limit={limit}")
    spreads_payload = fetch_json(f"/unified/spreads?kind=dex-cex&limit={limit}")

    arbs = (
        arbs_payload.get("opportunities")
        or arbs_payload.get("arbs")
        or arbs_payload.get("data")
        or []
    )
    spreads = spreads_payload.get("data") or spreads_payload.get("spreads") or []

    print(f"\n=== OpenAPI Hub Arb Snapshot ({time.strftime('%H:%M:%S UTC', time.gmtime())}) ===")
    print("\n[Prediction Market Arbs — Polymarket / Kalshi / Cross-Venue]")
    if not arbs:
        print("  (no active opportunities above threshold)")
    for row in arbs[:limit]:
        math_obj = row.get("math") if isinstance(row.get("math"), dict) else {}
        roi = math_obj.get("roi_percent") or math_obj.get("gross_roi_percent") or row.get("roi_pct") or 0
        title = _format_event(row)[:48]
        legs = row.get("legs") if isinstance(row.get("legs"), list) else []
        books = " / ".join(str(leg.get("book") or "?") for leg in legs if isinstance(leg, dict))
        status = str(row.get("status") or "")
        print(f"  {float(roi):6.2f}%  {title:<48}  {books:<22} {status}")

    print("\n[DEX <-> CEX Spreads]")
    if not spreads:
        print("  (no active spreads returned)")
    for row in spreads[:limit]:
        sym = str(row.get("symbol") or row.get("base") or "?")[:12]
        pct = row.get("midPct") if row.get("midPct") is not None else (row.get("grossPct") or 0)
        buy = row.get("buy") if isinstance(row.get("buy"), dict) else {}
        sell = row.get("sell") if isinstance(row.get("sell"), dict) else {}
        buy_v = buy.get("exchange") or row.get("buy_venue") or "?"
        sell_v = sell.get("exchange") or row.get("sell_venue") or "?"
        net = str(row.get("network") or "")[:10]
        liq = float(row.get("liquidity") or 0)
        print(f"  {sym:<12} {float(pct):7.2f}%  {net:<10} buy={buy_v:<10} -> sell={sell_v:<10} liq=${liq:,.0f}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Watch live prediction arbs & DEX/CEX spreads via OpenAPI Hub.")
    parser.add_argument("--limit", type=int, default=8, help="Rows per section (default: 8)")
    parser.add_argument("--interval", type=float, default=15.0, help="Refresh seconds (default: 15)")
    parser.add_argument("--once", action="store_true", help="Fetch once and exit")
    args = parser.parse_args()

    try:
        while True:
            render_snapshot(args.limit)
            if args.once:
                return 0
            time.sleep(max(3.0, args.interval))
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
