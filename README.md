# SolNest — Everyday Solana Wallet Passport, Pre-Swap Check & DCA Companion

**Live Demo:** https://tran88487-art.github.io/solnest-app/

SolNest is an open-source, everyday **Solana Consumer App** designed to make crypto safe and intuitive for normal users: check any wallet's USD balance without signing, run a plain-English **Pre-Swap Safety Check** before buying any SPL token, backtest a 30-day DCA savings plan, and generate instant **Solana Pay** checkout links — powered by **live CoinGecko API v3 data** and **read-only Solana Mainnet JSON-RPC**.

---

## How Coingecko API is used

SolNest consumes CoinGecko API v3 (`https://api.coingecko.com/api/v3`) directly from the browser (`index.html`) and companion Python CLI (`solnest_dca.py`):

1. **`GET /simple/price`** (`ids=solana,jupiter-exchange-solana,bonk,pyth-network,usd-coin`): Powers live USD portfolio valuation in the Wallet Health Passport and converts USD checkout amounts into exact `SOL` for Solana Pay URIs.
2. **`GET /coins/solana/contract/{mint}`**: Pulls live token pricing, 24h price change, market cap, and Volume-to-MCap liquidity health for the plain-English **Pre-Swap Safety Check**.
3. **`GET /coins/{id}/market_chart?vs_currency=usd&days=30`**: Feeds the interactive **30-Day DCA & Savings Simulator** with historical USD pricing to calculate average entry price, accumulated tokens, and net gain/loss.
4. **`GET /coins/markets?vs_currency=usd&category=solana-ecosystem`**: Populates everyday consumer token quick-picks and popularity context.

---

## How Solana is used

All Solana Mainnet queries are strictly **read-only** via JSON-RPC failover (`solana-rpc.publicnode.com` with `solana.drpc.org` fallback) — zero private keys, zero wallet draining risk:

1. **Zero-Signing Wallet Passport (`getBalance`, `getTokenAccountsByOwner`):** Displays native SOL holdings, USD net worth, and non-zero SPL token counts (with graceful public-RPC fallback) for any pasted Solana address.
2. **Pre-Swap On-Chain Authority Audit (`getAccountInfo` `jsonParsed`):** Verifies whether an SPL token's `mintAuthority` and `freezeAuthority` are revoked (`null`), translating raw flags into simple consumer badges (`SAFE TO HOLD / SWAP` vs `USE CAUTION`).
3. **Solana Pay Link Builder (`solana:<recipient>?amount=...&label=...`):** Generates spec-compliant Solana Pay transfer URIs denominated in USD at real-time CoinGecko SOL exchange rates.

---

## Screenshots

### 1. Wallet Health Passport & Pre-Swap Safety Check
![SolNest Wallet & Pre-Swap Check](docs/screenshots/01-passport-swap.png)

### 2. Visual 30-Day DCA & Savings Simulator
![SolNest 30D DCA Simulator](docs/screenshots/02-dca-simulator.png)

### 3. Solana Pay Checkout & Weekly Consumer Digest
![SolNest Solana Pay Digest](docs/screenshots/03-solanapay-digest.png)

---

## Quick Start

1. **Open the live hosted app:** https://tran88487-art.github.io/solnest-app/
2. Or run locally with zero dependencies:
   - Open `index.html` via any local static server (`python -m http.server 8090`).
   - Run the companion CLI offline self-test or live 30d DCA summary:
     ```bash
     python solnest_dca.py --fixture-test
     python solnest_dca.py --asset SOL --amount 25
     ```

---

## What Was Built (December 2026)

Created fresh from scratch in December 2026:
- Complete client-side vanilla HTML/CSS/ES2022 Solana consumer web app (`index.html`)
- Zero-dependency Python consumer DCA & Solana Pay CLI (`solnest_dca.py`)
- Live verified CoinGecko API v3 + Solana JSON-RPC integration with zero backend required

---

## Attribution

Market prices, historical 30-day charts, and token metadata are **[provided by CoinGecko](https://www.coingecko.com/en/api)**.
