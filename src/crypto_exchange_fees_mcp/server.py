"""MCP server: crypto exchange trading fees, each figure read from the official fee page.

Data: https://github.com/BestBerlin/crypto-exchange-fees (CC BY 4.0, NexuAlpha).
The live dataset is fetched from GitHub and cached; a bundled copy is the fallback.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from importlib import resources
from typing import Literal, Optional

from mcp.server.mcpserver import MCPServer

DATA_URL = "https://raw.githubusercontent.com/BestBerlin/crypto-exchange-fees/main/data/exchanges.json"
CACHE_SECONDS = 6 * 3600
ATTRIBUTION = ("Fee data: NexuAlpha (https://nexualpha.com/rates), each figure read from the "
               "exchange's official fee page; confirm on the exchange before trading.")

LIVE_RADAR_URL = "https://nexualpha.com/intel/execution-cost-radar.json"
LIVE_RADAR_PAGE = "https://nexualpha.com/calculator#real-cost-radar"
LIVE_RADAR_CACHE_SECONDS = 30
LIVE_RADAR_TIMEOUT_SECONDS = 8
LIVE_RADAR_SYMBOLS = ("BTC", "ETH", "SOL")
LIVE_RADAR_TIERS = (10000, 50000, 100000, 500000)
_RADAR_TO_DATASET_SLUG = {"gate-io": "gate"}
LIVE_ATTRIBUTION = (
    "Live L2 perpetual orderbook snapshot from NexuAlpha public feed "
    f"({LIVE_RADAR_PAGE}); no API key required. Public real-time estimate, "
    "not financial advice."
)

mcp = MCPServer("crypto-exchange-fees")
_cache: dict = {"at": 0.0, "data": None}
_radar_cache: dict = {"at": 0.0, "data": None}


def load(force: bool = False) -> dict:
    if not force and _cache["data"] and time.time() - _cache["at"] < CACHE_SECONDS:
        return _cache["data"]
    try:
        with urllib.request.urlopen(DATA_URL, timeout=10) as r:
            data = json.load(r)
    except Exception:
        data = json.loads(resources.files(__package__).joinpath("exchanges.json").read_text("utf-8"))
    _cache.update(at=time.time(), data=data)
    return data


def _find(name: str) -> Optional[dict]:
    key = name.strip().lower().replace(".io", "").replace(" ", "")
    for e in load()["exchanges"]:
        if key in (e["slug"], e["name"].lower().replace(" ", "")):
            return e
    return None


def _row(e: dict) -> dict:
    return {
        "exchange": e["name"],
        "type": e["type"],
        "spot": {k: e["fees"]["spot"][k] for k in ("maker_pct", "taker_pct")},
        "perp": {k: e["fees"]["perp"][k] for k in ("maker_pct", "taker_pct")},
        "status": e["status"],
        "verified_on": e["verified_on"],
        "official_source": e["sources"][0] if e["sources"] else None,
        "details": e["profile"],
    }


@mcp.tool()
def list_exchanges() -> dict:
    """List the exchanges covered, with type (cex, dex, perp-dex) and verification status."""
    d = load()
    return {"as_of": d["as_of"],
            "exchanges": [{"name": e["name"], "slug": e["slug"], "type": e["type"],
                           "status": e["status"]} for e in d["exchanges"]],
            "attribution": ATTRIBUTION}


@mcp.tool()
def get_exchange_fees(exchange: str) -> dict:
    """Base-tier spot and perpetual maker/taker fees (percent) for one exchange, with the
    official source URL, the date it was read, token discounts and a details page."""
    e = _find(exchange)
    if not e:
        return {"error": f"'{exchange}' is not covered",
                "covered": [x["name"] for x in load()["exchanges"]]}
    out = _row(e)
    out.update(notes={m: e["fees"][m]["note"] for m in ("spot", "perp")},
               fee_discount=e["fee_discount"], all_sources=e["sources"],
               attribution=ATTRIBUTION)
    return out


@mcp.tool()
def compare_fees(exchanges: list[str], market: Literal["spot", "perp"] = "spot") -> dict:
    """Compare base-tier maker/taker fees of several exchanges for spot or perpetuals,
    sorted by taker fee (lowest first; exchanges without a published figure last)."""
    rows, missing = [], []
    for name in exchanges:
        e = _find(name)
        if e:
            rows.append(_row(e))
        else:
            missing.append(name)
    rows.sort(key=lambda r: (r[market]["taker_pct"] is None, r[market]["taker_pct"] or 0))
    return {"market": market, "as_of": load()["as_of"], "rows": rows,
            "not_covered": missing, "attribution": ATTRIBUTION}


@mcp.tool()
def cheapest(market: Literal["spot", "perp"] = "spot",
             side: Literal["maker", "taker"] = "taker",
             exchange_type: Optional[Literal["cex", "dex", "perp-dex"]] = None,
             top: int = 5) -> dict:
    """Rank exchanges by base-tier fee for a market and order side (verified figures only)."""
    k = f"{side}_pct"
    rows = [_row(e) for e in load()["exchanges"]
            if e["status"] == "verified" and e["fees"][market][k] is not None
            and (exchange_type is None or e["type"] == exchange_type)]
    rows.sort(key=lambda r: r[market][k])
    return {"market": market, "side": side, "as_of": load()["as_of"],
            "ranking": rows[:max(1, min(top, 20))], "attribution": ATTRIBUTION}


@mcp.tool()
def estimate_trading_cost(exchange: str, notional_usd: float,
                          market: Literal["spot", "perp"] = "spot",
                          side: Literal["maker", "taker"] = "taker",
                          trades_per_month: int = 1) -> dict:
    """Estimate fee cost in USD at the base tier: notional x fee x trades. Excludes spread,
    slippage, funding, withdrawal fees, VIP tiers and token discounts."""
    e = _find(exchange)
    if not e:
        return {"error": f"'{exchange}' is not covered"}
    pct = e["fees"][market][f"{side}_pct"]
    if pct is None:
        return {"error": f"{e['name']} publishes no base-tier {market} {side} figure we could verify",
                "official_source": e["sources"][0] if e["sources"] else None}
    per_trade = notional_usd * pct / 100
    return {"exchange": e["name"], "market": market, "side": side, "fee_pct": pct,
            "cost_per_trade_usd": round(per_trade, 4),
            "cost_per_month_usd": round(per_trade * trades_per_month, 2),
            "excludes": "spread, slippage, funding, withdrawals, VIP tiers, token discounts",
            "details": e["profile"], "attribution": ATTRIBUTION}


def load_live_radar(force: bool = False, timeout: float = LIVE_RADAR_TIMEOUT_SECONDS) -> dict:
    if (not force and _radar_cache["data"] is not None
            and time.time() - _radar_cache["at"] < LIVE_RADAR_CACHE_SECONDS):
        return _radar_cache["data"]
    req = urllib.request.Request(
        LIVE_RADAR_URL,
        headers={
            "User-Agent": "crypto-exchange-fees-mcp/0.2.0",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.load(r)
    if not isinstance(data, dict) or not isinstance(data.get("venues"), dict):
        raise ValueError("Unexpected payload structure from live L2 radar feed")
    _radar_cache.update(at=time.time(), data=data)
    return data


def _normalize_symbol(symbol: str) -> str:
    s = str(symbol).strip().upper()
    for suffix in ("-PERP", "USDT", "USDC", "-USD", "/USD", "USD"):
        if s.endswith(suffix) and len(s) > len(suffix):
            s = s[: -len(suffix)]
            break
    return s


def _normalize_order_size(order_size_usd: int | float) -> Optional[int]:
    if isinstance(order_size_usd, bool):
        return None
    try:
        fval = float(order_size_usd)
    except (TypeError, ValueError):
        return None
    if fval.is_integer() and int(fval) in LIVE_RADAR_TIERS:
        return int(fval)
    return None


@mcp.tool()
def get_live_l2_execution_cost(
    symbol: Literal["BTC", "ETH", "SOL"] = "BTC",
    order_size_usd: Literal[10000, 50000, 100000, 500000] = 100000,
) -> dict:
    """Fetch live perpetual L2 orderbook spread and slippage across 6 exchanges
    (Binance, OKX, Bybit, Bitget, Gate, Hyperliquid) from NexuAlpha's public feed
    (no API key required), combined with verified base-tier perp taker fees to
    estimate one-way all-in execution cost in bps and USD."""
    norm_symbol = _normalize_symbol(symbol)
    if norm_symbol not in LIVE_RADAR_SYMBOLS:
        return {
            "error": f"Unsupported symbol '{symbol}'",
            "supported_symbols": list(LIVE_RADAR_SYMBOLS),
            "supported_order_sizes_usd": list(LIVE_RADAR_TIERS),
            "source_url": LIVE_RADAR_URL,
            "live_page": LIVE_RADAR_PAGE,
            "requires_api_key": False,
        }
    tier_int = _normalize_order_size(order_size_usd)
    if tier_int is None:
        return {
            "error": f"Unsupported order_size_usd '{order_size_usd}'",
            "supported_symbols": list(LIVE_RADAR_SYMBOLS),
            "supported_order_sizes_usd": list(LIVE_RADAR_TIERS),
            "source_url": LIVE_RADAR_URL,
            "live_page": LIVE_RADAR_PAGE,
            "requires_api_key": False,
        }
    try:
        radar = load_live_radar()
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError, ValueError) as exc:
        return {
            "error": f"Unable to fetch live L2 orderbook feed: {exc}",
            "symbol": norm_symbol,
            "order_size_usd": tier_int,
            "source_url": LIVE_RADAR_URL,
            "live_page": LIVE_RADAR_PAGE,
            "requires_api_key": False,
            "attribution": LIVE_ATTRIBUTION,
        }

    dataset = load()
    by_slug = {e["slug"]: e for e in dataset["exchanges"]}
    tier_key = str(tier_int)
    venues_out = []

    for venue_key, vdata in radar["venues"].items():
        dataset_slug = _RADAR_TO_DATASET_SLUG.get(venue_key, venue_key)
        fee_entry = by_slug.get(dataset_slug)
        exchange_name = fee_entry["name"] if fee_entry else venue_key
        perp_taker_pct = fee_entry["fees"]["perp"]["taker_pct"] if fee_entry else None
        base_fee_bps = round(perp_taker_pct * 100, 4) if perp_taker_pct is not None else None
        fee_meta = {
            "base_perp_taker_fee_bps": base_fee_bps,
            "fee_verified_on": fee_entry["verified_on"] if fee_entry else None,
            "official_fee_source": (
                fee_entry["sources"][0] if (fee_entry and fee_entry.get("sources")) else None
            ),
            "details": fee_entry["profile"] if fee_entry else None,
        }

        if not isinstance(vdata, dict) or not vdata.get("ok"):
            venues_out.append({
                "venue_key": venue_key,
                "exchange": exchange_name,
                "ok": False,
                "status": vdata.get("status") if isinstance(vdata, dict) else "error",
                "stale": bool(vdata.get("stale", True)) if isinstance(vdata, dict) else True,
                "read_at": vdata.get("readAt") if isinstance(vdata, dict) else None,
                "filled": False,
                "venue_error": (
                    vdata.get("error") or "venue feed unavailable"
                    if isinstance(vdata, dict) else "invalid venue payload"
                ),
                "avg_slippage_bps": None,
                "estimated_all_in_one_way_bps": None,
                "estimated_all_in_one_way_usd": None,
                **fee_meta,
            })
            continue

        row = next(
            (r for r in (vdata.get("rows") or [])
             if isinstance(r, dict) and str(r.get("symbol", "")).upper() == norm_symbol),
            None,
        )
        if row is None:
            venues_out.append({
                "venue_key": venue_key,
                "exchange": exchange_name,
                "ok": True,
                "status": vdata.get("status"),
                "stale": bool(vdata.get("stale", False)),
                "read_at": vdata.get("readAt"),
                "filled": False,
                "venue_error": f"{norm_symbol} row missing from venue feed",
                "avg_slippage_bps": None,
                "estimated_all_in_one_way_bps": None,
                "estimated_all_in_one_way_usd": None,
                **fee_meta,
            })
            continue

        tier = (row.get("tiers") or {}).get(tier_key) or {}
        filled = bool(tier.get("filled"))
        avg_slip = tier.get("avgSlippageBps")
        all_in_bps = (
            round(base_fee_bps + avg_slip, 4)
            if (filled and base_fee_bps is not None and avg_slip is not None)
            else None
        )
        all_in_usd = round(tier_int * all_in_bps / 10000, 2) if all_in_bps is not None else None

        venues_out.append({
            "venue_key": venue_key,
            "exchange": exchange_name,
            "ok": True,
            "status": vdata.get("status"),
            "stale": bool(vdata.get("stale", False)),
            "read_at": vdata.get("readAt"),
            "filled": filled,
            "best_bid": row.get("bestBid"),
            "best_ask": row.get("bestAsk"),
            "mid_price": row.get("midPrice"),
            "spread_bps": row.get("spreadBps"),
            "buy_slippage_bps": tier.get("buySlippageBps"),
            "sell_slippage_bps": tier.get("sellSlippageBps"),
            "avg_slippage_bps": avg_slip,
            "estimated_all_in_one_way_bps": all_in_bps,
            "estimated_all_in_one_way_usd": all_in_usd,
            "bid_depth_usd": row.get("bidDepthUsd"),
            "ask_depth_usd": row.get("askDepthUsd"),
            "levels_count": row.get("levelsCount"),
            **fee_meta,
        })

    venues_out.sort(key=lambda r: (
        r["estimated_all_in_one_way_bps"] is None,
        r["estimated_all_in_one_way_bps"] if r["estimated_all_in_one_way_bps"] is not None else float("inf"),
        r["avg_slippage_bps"] is None,
        r["avg_slippage_bps"] if r["avg_slippage_bps"] is not None else float("inf"),
        r["exchange"].lower(),
    ))

    return {
        "market": "perp",
        "symbol": norm_symbol,
        "order_size_usd": tier_int,
        "generated_at": radar.get("generatedAt"),
        "status": radar.get("status"),
        "stale": bool(radar.get("stale", False)),
        "data_type": "public_realtime_l2_orderbook",
        "requires_api_key": False,
        "fee_dataset_as_of": dataset.get("as_of"),
        "venues": venues_out,
        "methodology_note": (
            "Combines live perpetual L2 orderbook slippage (average of buy/sell impact at "
            "the selected order size) with verified base-tier (VIP0/regular) perpetual taker "
            "fees. Excludes funding rates, VIP tiers, token discounts, and partner rebates."
        ),
        "source_url": LIVE_RADAR_URL,
        "live_page": LIVE_RADAR_PAGE,
        "attribution": LIVE_ATTRIBUTION,
    }


def main():
    mcp.run()


if __name__ == "__main__":
    main()
