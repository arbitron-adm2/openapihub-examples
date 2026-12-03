---
name: openapihub-crypto-data
description: Query unified read-only crypto market data, perpetual funding rates, DEX/CEX spreads, stablecoin depegs, DeFi protocols (Aave, Morpho, Pendle, Uniswap, PancakeSwap, Aerodrome, CoW Swap, Orca, GoPlus), prediction markets (Polymarket, Kalshi), multi-chain blockchain explorer, and on-chain JSON-RPC via OpenAPI Hub (openapihub.dev) over REST or remote MCP.
---

# OpenAPI Hub (`openapihub.dev`) — Agent Skill

Use this skill when a user or coding agent needs live or historical crypto market data, cross-exchange spreads, perpetual funding rates, order books, deposit/withdrawal network status, DEX pool OHLCV, DeFi lending/yield/security data, prediction markets and cross-venue spreads, multi-chain blockchain explorer lookups, or read-only JSON-RPC.

> Note: `openapihub.dev` is an independent read-only gateway maintained under `arbitron-adm2`.

## Quick Start & Authentication

- **Keyless Low-Rate Sandbox:** Discovery routes, remote MCP (`https://openapihub.dev/mcp`), and core read-only market/DeFi endpoints work immediately without an API key (rate-limited per IP, returns `X-Hub-Tier: sandbox`).
- **Free Higher-Limit API Key:** Grab a free read-only key at [https://openapihub.dev/get-key](https://openapihub.dev/get-key) (Web / Ethereum SIWE / Telegram [@openapihubot](https://t.me/openapihubot)).
- Always load the key from `$API_HUB_KEY` and send it in the `X-Hub-Key` header.
- **Never** hardcode, print, log, echo, commit, or place `$API_HUB_KEY` in URLs, query parameters, prompts, or reports.

```bash
# Try keyless right away (sandbox):
curl -sS "https://openapihub.dev/unified/markets/venues"

# Or export a free higher-limit key from https://openapihub.dev/get-key:
export API_HUB_KEY="your-key-from-openapihub"
```

## Step 1: Discover Routes First (Unauthenticated)

Before guessing provider names or downloading large OpenAPI specs, discover matching routes and compact schema cards without authentication:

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
- Arbitrage use-case guide: `https://openapihub.dev/use-cases/crypto-arbitrage`
- Live provider & RPC status JSON: `https://openapihub.dev/status.json`
- OpenAPI specs: `https://openapihub.dev/openapi/unified.json` and `https://openapihub.dev/openapi/{provider}.json`

## Step 2: Core Read-Only Surfaces

Send `X-Hub-Key: $API_HUB_KEY` on authenticated calls (or omit the header for low-rate keyless sandbox testing on supported routes).

### 1. Unified Markets & Arbitrage (`/unified/...`)

Normalized read-only endpoints across CEX, PerpDEX, and DEX venues:

- `GET /unified/markets/venues` and `/unified/markets/search` — venue directory and canonical instrument search
- `GET /unified/markets/orderbook` — L2 order book snapshot with `depth_usd` and contract normalization
- `GET /unified/markets/klines` — OHLCV candlesticks across CEX, PerpDEX, and DEX
- `GET /unified/dex/pools/{chain}/{pool}/ohlcv` — pool-level OHLCV candles across EVM, Solana, Sui, TON, and Elysium
- `GET /unified/perps/funding` and `/unified/perps/tickers` — live perpetual funding APR and tickers
- `GET /unified/spreads` — cross-venue spreads (`spot-spot`, `futures-futures`, `spot-futures`, `funding-spread`, `dex-spot`, `dex-futures`, `dex-cex`, `dex-dex`, plus `enrich_vwap=true`)
- `GET /unified/events` — live exchange listings, delistings, and deposit/withdrawal status changes
- `GET /unified/depegs` — live stablecoin and wrapped-asset depeg tracker
- `GET /unified/predictions/arbs` — matched cross-venue prediction market spreads (Polymarket, Kalshi, and cross-venue books) with liquidity depth and freshness checks
- `GET /unified/cex/networks` — deposit/withdrawal network availability per venue and asset
- `POST /unified/markets/bulk` — read-only bulk market snapshots

Example:

```bash
curl -sS "https://openapihub.dev/unified/perps/funding?symbol=BTC"
curl -sS "https://openapihub.dev/unified/spreads?kind=dex-cex&limit=10"
curl -sS "https://openapihub.dev/unified/predictions/arbs?limit=10"
```

### 2. Permissionless DeFi, Prediction Markets & Bridges (`/run/{provider}/...`)

- **Lending & yield:** `aave` (v3/v4), `morpho` (Blue markets & MetaMorpho vaults), `pendle` (PT/YT/LP implied APY & OHLCV), `defillama`
- **DEX & routing:** `uniswap` (v2/v3/v4), `pancakeswap`, `aerodrome` (Slipstream), `orca`, `raydium`, `meteora`, `cowswap`, `dexscreener`, `geckoterminal`
- **Token security:** `goplus` (buy/sell tax, honeypot checks, wallet approvals, rugpull & simulation)
- **Prediction markets:** `polymarket`, `kalshi`, `limitless`, `manifold`, `myriad`
- **Cross-chain bridges:** `lifi`, `across`, `debridge`, `stargate`, `squid`, `rango`, `socket`, `rubic`, `skip_go`, `dzap`

### 3. Unified Blockchain Explorer (`/unified/explorer/...`)

Normalized read-only blockchain explorer across EVM (including Somnia, Plume, Hemi, Citrea, Elysium, Base, Arbitrum, Optimism, Monad, Sonic, Berachain) and non-EVM chain families (Solana, Bitcoin/UTXO, TON, TRON, Cosmos, Substrate, Sui, Aptos, NEAR, XRPL, Stellar, Hedera, Cardano, Algorand, Kaspa, Fuel, Aleo):

- `GET /unified/explorer/chains` — list supported chains and read capabilities
- `GET /unified/explorer/{chain}/address/{addr}/txs` — address transactions (cursor paginated)
- `GET /unified/explorer/{chain}/address/{addr}/internal-txs` — internal contract calls
- `GET /unified/explorer/{chain}/address/{addr}/token-transfers` — fungible and NFT transfers
- `GET /unified/explorer/{chain}/address/{addr}/tokens` — token balances with decimals and metadata
- `GET /unified/explorer/{chain}/tx/{hash}` — decoded transaction detail
- `GET /unified/explorer/{chain}/block/{id}` — block detail (`latest` or height/hash)
- `GET /unified/explorer/{chain}/token/{addr}/holders` — top token holders
- `GET /unified/explorer/{chain}/contract/{addr}/abi` and `/contract/{addr}/source` — verified ABI and source

Full guide (supports `Accept: text/markdown`): `https://openapihub.dev/docs/explorer`.

### 4. Multi-Chain JSON-RPC (`/rpc/{chain}` and `/ws/rpc/{chain}`)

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

### 5. Remote MCP Server

Connect AI coding agents directly over Streamable HTTP:

- Endpoint: `https://openapihub.dev/mcp`
- Server Card: `https://openapihub.dev/.well-known/mcp/server-card.json`
- Discovery (`initialize`, `ping`, `tools/list`) and sandbox tool calls work without a key; send `X-Hub-Key: $API_HUB_KEY` for full rate limits.
- Start with `discover_endpoints` or task tools (`markets_venues`, `markets_search`, `markets_tickers`, `markets_orderbook`, `markets_klines`, `markets_funding`, `markets_spreads`, `markets_events`, `markets_depegs`, `dex_pool_ohlcv`, `predictions_arbs`, `prediction_markets_search`, `bridge_quotes`, `explorer_chains`, `explorer_address_txs`, `explorer_address_tokens`, `explorer_tx_detail`, `explorer_contract_abi`, `rpc_call`, `run_endpoint`).

Claude Code setup:

```bash
# Keyless sandbox (start in 10 seconds):
claude mcp add --transport http openapihub https://openapihub.dev/mcp

# Full limits with a free key from https://openapihub.dev/get-key:
claude mcp add --transport http openapihub https://openapihub.dev/mcp \
  --header "X-Hub-Key: $API_HUB_KEY"
```

See `mcp/claude-code.json`, `mcp/cursor.json`, and `mcp/codex.toml` in this repository for client config templates.

## Operational Boundaries & Limitations

- **Strictly read-only:** OpenAPI Hub does not sign transactions, submit orders, broadcast raw transactions, or hold custody of funds. Write RPC methods are rejected.
- **No SLA / no uptime guarantee:** Upstream providers can throttle, change schemas, or experience outages. Check `https://openapihub.dev/status.json` for live provider health and honor HTTP `429` `Retry-After` headers.
- **Pass-through provider envelopes:** Provider routes (`/run/{provider}/...`) return upstream JSON inside a lightweight envelope (`source`, `path`, `status`, `data`). Inspect single-endpoint schema cards before assuming field names.
- **Issue reporting:** Authenticated clients can report broken routes or schema mismatches via `POST https://openapihub.dev/feedback` or the `report_issue` MCP tool.
