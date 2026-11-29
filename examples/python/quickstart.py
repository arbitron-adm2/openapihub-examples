#!/usr/bin/env python3
"""OpenAPI Hub Python quickstart (zero external dependencies, stdlib urllib).

Usage:
    python3 examples/python/quickstart.py --query "perpetual funding rates"
    API_HUB_KEY="..." python3 examples/python/quickstart.py --query "token price"
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

DEFAULT_BASE_URL = "https://openapihub.dev"


def request_json(
    base_url: str,
    path: str,
    *,
    method: str = "GET",
    params: dict[str, Any] | None = None,
    body: dict[str, Any] | None = None,
    api_key: str | None = None,
    timeout: float = 20.0,
) -> dict[str, Any]:
    url = base_url.rstrip("/") + path
    if params:
        query = urllib.parse.urlencode(
            {k: v for k, v in params.items() if v is not None},
            doseq=True,
        )
        if query:
            url = f"{url}?{query}"

    headers = {
        "Accept": "application/json",
        "User-Agent": "openapihub-examples-python/1.0",
    }
    data: bytes | None = None
    if api_key:
        headers["X-Hub-Key"] = api_key
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        retry_after = exc.headers.get("Retry-After")
        hint = f" (Retry-After: {retry_after}s)" if retry_after else ""
        raise RuntimeError(f"HTTP {exc.code}{hint} for {method} {path}: {detail[:300]}") from exc


def discover(base_url: str, query: str, limit: int = 3) -> dict[str, Any]:
    """Unauthenticated task-to-endpoint discovery."""
    return request_json(
        base_url,
        "/discover",
        params={"q": query, "limit": limit},
    )


def batch_token_snapshot(
    base_url: str,
    api_key: str,
    chain: str,
    addresses: list[str],
) -> dict[str, Any]:
    """Fetch price, liquidity, and 24h volume for token addresses in one request."""
    return request_json(
        base_url,
        "/batch/tokens",
        method="POST",
        body={"chain": chain, "addresses": addresses},
        api_key=api_key,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="OpenAPI Hub Python quickstart")
    parser.add_argument("--query", default="token price", help="Natural-language discovery query")
    parser.add_argument("--limit", type=int, default=3, help="Max routes per discovery step")
    parser.add_argument(
        "--base-url",
        default=os.environ.get("OPENAPIHUB_BASE_URL", DEFAULT_BASE_URL),
        help="OpenAPI Hub base URL",
    )
    args = parser.parse_args()

    print(f"==> Discovering routes for query: {args.query!r}")
    disc = discover(args.base_url, args.query, limit=args.limit)
    print(f"Matched providers: {disc.get('providers', [])}")
    for step in disc.get("pipeline", []):
        print(f"\nStep [{step.get('role')}]: {step.get('title')}")
        for route in step.get("routes", [])[: args.limit]:
            print(
                f"  - {route.get('method')} {route.get('full_path')} "
                f"({route.get('provider')}): {route.get('summary', '')[:90]}"
            )

    api_key = os.environ.get("API_HUB_KEY", "").strip()
    if not api_key:
        print(
            "\nAPI_HUB_KEY is not set; skipping authenticated calls. "
            "Get a free key via https://t.me/openapihubot and export API_HUB_KEY."
        )
        return 0

    print("\n==> Authenticated POST /batch/tokens (WETH on Base)")
    snapshot = batch_token_snapshot(
        args.base_url,
        api_key,
        chain="base",
        addresses=["0x4200000000000000000000000000000000000006"],
    )
    print(json.dumps(snapshot, indent=2)[:1200])
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as err:
        print(f"Error: {err}", file=sys.stderr)
        raise SystemExit(1)
