#!/usr/bin/env python3
"""SolNest — Everyday Solana Wallet Passport, Pre-Swap Check, DCA Simulator & Solana Pay CLI."""

from __future__ import annotations

import argparse
import json
import math
import os
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

COINGECKO_BASE = "https://api.coingecko.com/api/v3"
SOLANA_RPC_DEFAULT = os.getenv("SOLANA_RPC_URL", "https://solana-rpc.publicnode.com")

TOKEN_PRESETS = {
    "SOL": {"id": "solana", "mint": "So11111111111111111111111111111111111111112", "name": "Solana"},
    "JUP": {"id": "jupiter-exchange-solana", "mint": "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN", "name": "Jupiter"},
    "BONK": {"id": "bonk", "mint": "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263", "name": "Bonk"},
    "PYTH": {"id": "pyth-network", "mint": "HZ1JovNiVvGrGNiiYvEozEVgZ58xaU3RKwX8eACQBCt3", "name": "Pyth"},
    "USDC": {"id": "usd-coin", "mint": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v", "name": "USD Coin"},
}


def http_json(url: str, payload: dict[str, Any] | None = None, timeout: int = 12) -> Any:
    headers = {"Accept": "application/json", "User-Agent": "SolNest-Consumer-App/1.0"}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def simulate_dca_from_prices(prices: list[float], amount_per_period: float = 25.0) -> dict[str, Any]:
    """Compute everyday DCA average entry cost, accumulated tokens, and current PnL."""
    clean = [float(p) for p in prices if p and float(p) > 0]
    if len(clean) < 2:
        raise ValueError("Need at least 2 price samples for DCA simulation")
    total_invested = amount_per_period * len(clean)
    total_units = sum(amount_per_period / p for p in clean)
    latest_price = clean[-1]
    current_value = total_units * latest_price
    avg_buy_price = total_invested / total_units
    pnl_usd = current_value - total_invested
    pnl_pct = (pnl_usd / total_invested) * 100.0
    return {
        "periods": len(clean),
        "amount_per_period_usd": round(amount_per_period, 2),
        "total_invested_usd": round(total_invested, 2),
        "total_units": round(total_units, 6),
        "avg_buy_price_usd": round(avg_buy_price, 6),
        "latest_price_usd": round(latest_price, 6),
        "current_value_usd": round(current_value, 2),
        "pnl_usd": round(pnl_usd, 2),
        "pnl_pct": round(pnl_pct, 2),
    }


def consumer_safety_verdict(mint_authority: str | None, freeze_authority: str | None) -> dict[str, Any]:
    """Translate raw SPL authority flags into consumer-friendly safety verdicts."""
    score = 100
    warnings = []
    if mint_authority:
        score -= 45
        warnings.append("Supply can still be minted by creator")
    if freeze_authority:
        score -= 40
        warnings.append("Creator can freeze token transfers")
    label = "SAFE TO HOLD / SWAP" if score >= 85 else ("USE CAUTION" if score >= 50 else "HIGH RISK TOKEN")
    return {
        "safety_score": max(0, score),
        "consumer_badge": label,
        "mint_revoked": mint_authority is None,
        "freeze_revoked": freeze_authority is None,
        "warnings": warnings,
    }


def build_solana_pay_uri(recipient: str, amount_sol: float, label: str = "SolNest Checkout", memo: str = "") -> str:
    """Build a spec-compliant Solana Pay transfer request URI (solana:<recipient>?...)."""
    params: dict[str, str] = {"amount": f"{amount_sol:.4f}", "label": label}
    if memo:
        params["memo"] = memo
    return f"solana:{recipient}?{urllib.parse.urlencode(params)}"


def run_fixture_test() -> dict[str, Any]:
    dca = simulate_dca_from_prices([60.0, 58.0, 61.5, 63.0], amount_per_period=25.0)
    safe = consumer_safety_verdict(None, None)
    risky = consumer_safety_verdict("MintAuth1111111111111111111111111111111111", None)
    pay_uri = build_solana_pay_uri(
        "G9uit3qBMiG8yMkx2wzacxgoirvkHPhUvad3BQcavomN",
        0.5,
        label="SolNest Savings Goal",
        memo="dca-week-1",
    )
    assert dca["periods"] == 4 and dca["total_invested_usd"] == 100.0
    assert safe["safety_score"] == 100 and safe["consumer_badge"] == "SAFE TO HOLD / SWAP"
    assert risky["safety_score"] == 55 and not risky["mint_revoked"]
    assert pay_uri.startswith("solana:G9uit3qBMiG8yMkx2wzacxgoirvkHPhUvad3BQcavomN?")
    return {
        "status": "SOLNEST_FIXTURE_OK",
        "dca": dca,
        "safe": safe,
        "risky": risky,
        "pay_uri": pay_uri,
        "attribution": "Data provided by CoinGecko (https://www.coingecko.com/en/api)",
    }


def run_live(asset: str = "SOL", weekly_usd: float = 25.0) -> dict[str, Any]:
    preset = TOKEN_PRESETS.get(asset.upper(), TOKEN_PRESETS["SOL"])
    chart = http_json(f"{COINGECKO_BASE}/coins/{preset['id']}/market_chart?vs_currency=usd&days=30&interval=daily")
    prices = [float(p[1]) for p in chart.get("prices", [])][-5:]
    dca = simulate_dca_from_prices(prices, amount_per_period=weekly_usd)
    return {
        "asset": asset.upper(),
        "dca_summary": dca,
        "attribution": "Data provided by CoinGecko (https://www.coingecko.com/en/api)",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="SolNest consumer DCA & pre-swap companion CLI")
    parser.add_argument("--fixture-test", action="store_true", help="Run deterministic offline checks")
    parser.add_argument("--asset", default="SOL", help="Asset ticker (SOL, JUP, BONK, PYTH, USDC)")
    parser.add_argument("--amount", type=float, default=25.0, help="USD saved per period")
    args = parser.parse_args()
    out = run_fixture_test() if args.fixture_test else run_live(args.asset, args.amount)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
