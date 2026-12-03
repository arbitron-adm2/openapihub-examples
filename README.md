# OpenAPI Hub Examples

Python, TypeScript, cURL, and MCP quickstart examples for **[OpenAPI Hub](https://openapihub.dev)** (`openapihub.dev`) — a unified read-only crypto market data, DeFi, prediction markets, blockchain explorer, JSON-RPC, and remote MCP gateway.

> Note: `openapihub.dev` is an independent project maintained under `arbitron-adm2` and is not affiliated with any third-party organization of a similar name.

## Quick Links

- Docs & Live Playground: https://openapihub.dev
- Get a Free API Key (Keyless Sandbox / SIWE / Telegram): https://openapihub.dev/get-key
- Crypto Arbitrage Guide: https://openapihub.dev/use-cases/crypto-arbitrage
- Agent Index: https://openapihub.dev/llms.txt
- Task Discovery (unauthenticated): `GET https://openapihub.dev/discover?q=<task>`
- Remote MCP Endpoint (Streamable HTTP): `https://openapihub.dev/mcp`
- Live Status JSON: https://openapihub.dev/status.json
- Updates Channel (EN): [@openapihub_en](https://t.me/openapihub_en)

## Zero-Signup Sandbox & Authentication

You can try core read-only market, DeFi, and MCP endpoints **without an API key** (low-rate keyless sandbox per IP):

```bash
curl -sS "https://openapihub.dev/unified/markets/venues"
```

When you need full rate limits, get a free read-only API key at [https://openapihub.dev/get-key](https://openapihub.dev/get-key) (or via [@openapihubot](https://t.me/openapihubot)).

Always load `API_HUB_KEY` from your environment or secret store and pass it in the `X-Hub-Key` request header. Never hardcode the key in source files, URLs, prompts, logs, or committed config files.

```bash
export API_HUB_KEY="your-key-from-openapihub"
```

## Examples Included

| Path | Description |
| --- | --- |
| `examples/prediction-arb-watcher/watch.py` | Zero-dependency live Prediction Market Arb (Polymarket/Kalshi) & DEX/CEX Spread watcher (works in keyless sandbox) |
| `examples/perp-funding-radar/radar.py` | Zero-dependency Perpetual Funding APR & DeFi Yield Radar (Aave / Morpho / Pendle, works in keyless sandbox) |
| `examples/curl/discover_and_call.sh` | Unauthenticated `/discover`, `/status.json`, and authenticated `X-Hub-Key` REST + batch token lookup |
| `examples/python/quickstart.py` | Zero-dependency Python (stdlib `urllib`) discovery, schema card inspection, and authenticated route calls |
| `examples/typescript/quickstart.ts` | Zero-dependency TypeScript / Node.js (`fetch`) discovery and authenticated REST calls |
| `mcp/claude-code.json` | Streamable HTTP MCP config for Claude Code |
| `mcp/cursor.json` | Streamable HTTP MCP config for Cursor |
| `mcp/codex.toml` | Streamable HTTP MCP config for Codex CLI |

## Running the Examples

### Live Arbitrage & Funding Starters (Python 3.10+, zero dependencies, keyless sandbox ready)

```bash
# Prediction market arbs + DEX/CEX spreads (no API key needed for --once sandbox test):
python3 examples/prediction-arb-watcher/watch.py --once

# Perpetual funding APR + Aave/Morpho/Pendle yields:
python3 examples/perp-funding-radar/radar.py --once
```

### cURL / Bash

```bash
# Unauthenticated discovery works without a key:
bash examples/curl/discover_and_call.sh "wallet portfolio"

# Authenticated REST call (requires API_HUB_KEY in env):
API_HUB_KEY="..." bash examples/curl/discover_and_call.sh "token price"
```

### Python (3.10+, zero external dependencies)

```bash
python3 examples/python/quickstart.py --query "perpetual funding rates"
# With API_HUB_KEY exported, also runs authenticated sample calls:
API_HUB_KEY="..." python3 examples/python/quickstart.py --query "token price"
```

### TypeScript (Node.js 22+ native TS or `tsx`)

```bash
node examples/typescript/quickstart.ts "prediction markets"
# With API_HUB_KEY exported, also runs authenticated sample calls:
API_HUB_KEY="..." node examples/typescript/quickstart.ts "token price"
```

### Remote MCP Setup

Remote MCP is served over Streamable HTTP at `https://openapihub.dev/mcp`. Discovery (`initialize`, `ping`, `tools/list`) and low-rate sandbox tool calls work without authentication; pass `X-Hub-Key` for full limits.

- **Claude Code CLI (keyless sandbox):**
  ```bash
  claude mcp add --transport http openapihub https://openapihub.dev/mcp
  ```
- **Claude Code CLI (with free higher-limit key):**
  ```bash
  claude mcp add --transport http openapihub https://openapihub.dev/mcp \
    --header "X-Hub-Key: $API_HUB_KEY"
  ```
- **Claude Code project config:** see [`mcp/claude-code.json`](mcp/claude-code.json)
- **Cursor:** see [`mcp/cursor.json`](mcp/cursor.json)
- **Codex CLI (`~/.codex/config.toml`):** see [`mcp/codex.toml`](mcp/codex.toml)

## Install as an Agent Skill

Install [`SKILL.md`](SKILL.md) (`openapihub-crypto-data`) into Claude Code, Codex, Cursor, OpenClaw, or other Agent Skills-compatible coding agents:

```bash
npx skills add arbitron-adm2/openapihub-examples
```

## License

MIT — see [`LICENSE`](LICENSE).
