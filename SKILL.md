---
name: openapihub-crypto-data
description: Query unified read-only crypto market data, spreads, funding rates, order books, blockchain explorer history, multi-chain JSON-RPC, and remote MCP tools via OpenAPI Hub (openapihub.dev) using $API_HUB_KEY.
---

# OpenAPI Hub (`openapihub.dev`) — Agent Skill

Use this skill when a user or coding agent needs live or historical crypto market data, cross-exchange spreads, perpetual funding rates, order books, deposit/withdrawal network status, wallet portfolios, blockchain explorer reads, on-chain entity intelligence, prediction markets, X (Twitter) search, or read-only multi-chain JSON-RPC.

> Note: `openapihub.dev` is an independent read-only gateway maintained under `arbitron-adm2`.

## Authentication & Secret Handling

- Obtain a free read-only API key from the Telegram bot: [@openapihubot](https://t.me/openapihubot).
- Always load the key from an environment variable (`$API_HUB_KEY`) or secret store and pass it in the `X-Hub-Key` HTTP header.
- **Never** hardcode, print, log, echo, commit, or place `$API_HUB_KEY` in URLs, query parameters, prompts, or reports.

```bash
export API_HUB_KEY="your-key-from-openapihubot"
```

## Step 1: Discover Routes First (Unauthenticated)

Before guessing provider names or downloading large OpenAPI specs, discover matching routes and capability cards without authentication:

```bash
# Task-based route discovery (JSON or Accept: text/markdown)
curl -sS --get "https://openapihub.dev/discover" \
  --data-urlencode "q=perpetual funding rates" \
  --data-urlencode "limit=5"

# Single-endpoint compact schema card
curl -sS --get "https://openapihub.dev/providers/defillama/endpoint" \
  --data-urlencode "method=GET" \
  --data-urlencode "path=/protocols"
```

Key unauthenticated reference indexes:

- Agent index: `https://openapihub.dev/llms.txt`
- Full compact Markdown reference: `https://openapihub.dev/llms-full.txt`
- Capability directory: `https://openapihub.dev/capabilities`
- Live provider & RPC status JSON: `https://openapihub.dev/status.json`
- Per-provider OpenAPI: `https://openapihub.dev/openapi/{provider}.json`

## Step 2: Core Read-Only Surfaces

All authenticated REST, RPC, and MCP tool calls send `X-Hub-Key: $API_HUB_KEY`.

### 1. Unified Markets (`/unified/...`)

Normalized read-only endpoints across CEX, Perp-DEX, and DEX venues:

- `GET https://openapihub.dev/unified/spreads` — cross-venue price spreads
- `GET https://openapihub.dev/unified/perps/funding` — live perpetual funding rates
- `GET https://openapihub.dev/unified/perps/tickers` — perpetual market tickers
- `GET https://openapihub.dev/unified/markets/orderbook` — L2 order book snapshot
- `GET https://openapihub.dev/unified/markets/klines` — OHLCV candlesticks
- `GET https://openapihub.dev/unified/markets/search` and `/unified/markets/venues` — instrument search and venue directory
- `GET https://openapihub.dev/unified/cex/networks` — deposit/withdrawal network availability per venue and asset
- `POST https://openapihub.dev/unified/markets/bulk` — read-only bulk market snapshots

Example:

```bash
curl -sS -H "X-Hub-Key: $API_HUB_KEY" \
  "https://openapihub.dev/unified/perps/funding?symbol=BTC"

curl -sS -H "X-Hub-Key: $API_HUB_KEY" \
  "https://openapihub.dev/unified/spreads?symbol=BTC"

curl -sS -H "X-Hub-Key: $API_HUB_KEY" \
  "https://openapihub.dev/unified/cex/networks?asset=USDT"
```

### 2. Unified Blockchain Explorer (`/unified/explorer/...`)

Normalized read-only blockchain explorer across EVM and non-EVM chain families (EVM, Solana, UTXO, TON, TRON, Cosmos, Substrate, Sui, Aptos, NEAR, XRPL, Stellar, Hedera):

- `GET /unified/explorer/chains` — list supported chains and read capabilities
- `GET /unified/explorer/{chain}/address/{addr}/txs` — address transactions (cursor paginated)
- `GET /unified/explorer/{chain}/address/{addr}/internal-txs` — internal contract calls
- `GET /unified/explorer/{chain}/address/{addr}/token-transfers` — fungible and NFT transfers
- `GET /unified/explorer/{chain}/address/{addr}/tokens` — token balances with decimals and metadata
- `GET /unified/explorer/{chain}/tx/{hash}` — decoded transaction detail
- `GET /unified/explorer/{chain}/block/{id}` — block detail
- `GET /unified/explorer/{chain}/token/{addr}/holders` — top token holders
- `GET /unified/explorer/{chain}/contract/{addr}/abi` and `/contract/{addr}/source` — verified ABI and source

Full guide (supports `Accept: text/markdown`): `https://openapihub.dev/docs/explorer`.

### 3. Multi-Chain JSON-RPC (`/rpc/{chain}` and `/ws/rpc/{chain}`)

Standard read-only JSON-RPC (including archive historical state reads and bounded `eth_getLogs`):

- HTTP JSON-RPC: `POST https://openapihub.dev/rpc/{chain}` (supports single and read-only batch JSON-RPC calls; write/broadcast methods are refused)
- WebSocket JSON-RPC: `wss://openapihub.dev/ws/rpc/{chain}`

Example:

```bash
curl -sS -X POST "https://openapihub.dev/rpc/ethereum" \
  -H "Content-Type: application/json" \
  -H "X-Hub-Key: $API_HUB_KEY" \
  -d '{"jsonrpc":"2.0","id":1,"method":"eth_blockNumber","params":[]}'
```

### 4. Batch Token & Pool Snapshots (`/batch/...`)

- `POST https://openapihub.dev/batch/tokens` — batch token price, liquidity, volume, FDV, and market cap
- `POST https://openapihub.dev/batch/pools` — batch DEX pool reserves, liquidity, and volume

### 5. Remote MCP Server

Connect AI coding agents directly over Streamable HTTP:

- Endpoint: `https://openapihub.dev/mcp`
- Server Card: `https://openapihub.dev/.well-known/mcp/server-card.json`
- Discovery methods (`initialize`, `notifications/initialized`, `ping`, `tools/list`) work without authentication; `tools/call` requires `X-Hub-Key: $API_HUB_KEY`.
- Start with the `discover_endpoints` tool or task tools (`markets_spreads`, `markets_funding`, `markets_orderbook`, `explorer_address_txs`, `explorer_address_tokens`, `explorer_tx_detail`, `rpc_call`, `wallet_overview`, `token_market`, `prediction_markets_search`, `bridge_quotes`, `entity_lookup`, `x_search`).

Claude Code setup:

```bash
claude mcp add --transport http openapi-hub https://openapihub.dev/mcp \
  --header "X-Hub-Key: $API_HUB_KEY"
```

See `mcp/claude-code.json`, `mcp/cursor.json`, and `mcp/codex.toml` in this repository for client config templates.

## Operational Boundaries & Limitations

- **Strictly read-only:** OpenAPI Hub does not sign transactions, submit orders, broadcast raw transactions, or hold custody of funds. Write RPC methods are rejected.
- **No SLA / no uptime guarantee:** Upstream providers can throttle, change schemas, or experience outages. Check `https://openapihub.dev/status.json` for live provider health and honor HTTP `429` `Retry-After` headers.
- **Pass-through provider envelopes:** Provider proxy routes (`/run/{provider}/...`) return upstream JSON inside a lightweight envelope (`source`, `path`, `status`, `data`). Inspect single-endpoint schema cards before assuming field names.
- **Issue reporting:** Authenticated clients can report broken routes or schema mismatches via `POST https://openapihub.dev/feedback` or the `report_issue` MCP tool.
