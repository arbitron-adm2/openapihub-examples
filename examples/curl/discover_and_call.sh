#!/usr/bin/env bash
set -euo pipefail

# OpenAPI Hub cURL quickstart:
# 1. Unauthenticated task discovery via GET /discover?q=...
# 2. Authenticated REST call using API_HUB_KEY from environment (X-Hub-Key)
#
# Never hardcode API_HUB_KEY in scripts or URLs.

BASE_URL="${OPENAPIHUB_BASE_URL:-https://openapihub.dev}"
QUERY="${1:-token price}"

echo "==> 1. Unauthenticated task discovery: GET /discover"
curl -sS --fail-with-body \
  --get "${BASE_URL}/discover" \
  --data-urlencode "q=${QUERY}" \
  --data-urlencode "limit=3"
echo ""

echo "==> 2. Live provider status: GET /status.json (first 400 bytes)"
curl -sS --fail-with-body "${BASE_URL}/status.json" | head -c 400
echo ""

if [[ -z "${API_HUB_KEY:-}" ]]; then
  echo ""
  echo "API_HUB_KEY is not set; skipping authenticated calls."
  echo "Get a free key from https://t.me/openapihubot and export API_HUB_KEY."
  exit 0
fi

echo ""
echo "==> 3. Authenticated batch token snapshot: POST /batch/tokens (WETH on Base)"
curl -sS --fail-with-body \
  -X POST "${BASE_URL}/batch/tokens" \
  -H "Content-Type: application/json" \
  -H "X-Hub-Key: ${API_HUB_KEY}" \
  -d '{"chain":"base","addresses":["0x4200000000000000000000000000000000000006"]}'
echo ""

echo ""
echo "==> 4. Authenticated provider route: GET /run/defillama/protocols (trimmed)"
curl -sS --fail-with-body \
  -H "X-Hub-Key: ${API_HUB_KEY}" \
  "${BASE_URL}/run/defillama/protocols" | head -c 500
echo ""
