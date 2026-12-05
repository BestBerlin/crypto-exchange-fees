import io
import json
import pathlib
import urllib.error

import pytest

from crypto_exchange_fees_mcp import server

DATA = json.loads((pathlib.Path(__file__).parent.parent / "data" / "exchanges.json").read_text())

SAMPLE_RADAR = {
    "generatedAt": "2026-12-05T03:00:00.000Z",
    "status": "fresh",
    "stale": False,
    "ok": True,
    "venues": {
        "binance": {
            "ok": True,
            "readAt": "2026-12-05T03:00:00.000Z",
            "status": "fresh",
            "stale": False,
            "error": None,
            "rows": [
                {
                    "symbol": "BTC",
                    "bestBid": 50000.0,
                    "bestAsk": 50000.1,
                    "midPrice": 50000.05,
                    "spreadBps": 0.02,
                    "bidDepthUsd": 900000,
                    "askDepthUsd": 950000,
                    "levelsCount": 100,
                    "tiers": {
                        "100000": {
                            "filled": True,
                            "buySlippageBps": 0.12,
                            "sellSlippageBps": 0.08,
                            "avgSlippageBps": 0.10,
                        },
                        "500000": {
                            "filled": True,
                            "buySlippageBps": 0.80,
                            "sellSlippageBps": 0.90,
                            "avgSlippageBps": 0.85,
                        },
                    },
                }
            ],
        },
        "gate-io": {
            "ok": True,
            "readAt": "2026-12-05T03:00:00.000Z",
            "status": "fresh",
            "stale": False,
            "error": None,
            "rows": [
                {
                    "symbol": "BTC",
                    "bestBid": 49999.5,
                    "bestAsk": 50000.5,
                    "midPrice": 50000.0,
                    "spreadBps": 0.20,
                    "bidDepthUsd": 400000,
                    "askDepthUsd": 410000,
                    "levelsCount": 100,
                    "tiers": {
                        "100000": {
                            "filled": True,
                            "buySlippageBps": 1.40,
                            "sellSlippageBps": 1.00,
                            "avgSlippageBps": 1.20,
                        },
                        "500000": {
                            "filled": False,
                            "buySlippageBps": None,
                            "sellSlippageBps": None,
                            "avgSlippageBps": None,
                        },
                    },
                }
            ],
        },
        "hyperliquid": {
            "ok": True,
            "readAt": "2026-12-05T03:00:00.000Z",
            "status": "fresh",
            "stale": False,
            "error": None,
            "rows": [
                {
                    "symbol": "BTC",
                    "bestBid": 50001.0,
                    "bestAsk": 50002.0,
                    "midPrice": 50001.5,
                    "spreadBps": 0.20,
                    "bidDepthUsd": 3000000,
                    "askDepthUsd": 2500000,
                    "levelsCount": 20,
                    "tiers": {
                        "100000": {
                            "filled": True,
                            "buySlippageBps": 0.15,
                            "sellSlippageBps": 0.15,
                            "avgSlippageBps": 0.15,
                        },
                        "500000": {
                            "filled": False,
                            "buySlippageBps": None,
                            "sellSlippageBps": None,
                            "avgSlippageBps": None,
                        },
                    },
                }
            ],
        },
        "okx": {
            "ok": False,
            "readAt": "2026-12-05T02:55:00.000Z",
            "status": "error",
            "stale": True,
            "error": "upstream timeout",
            "rows": [],
        },
    },
}


class _FakeResponse:
    def __init__(self, payload: bytes):
        self._buf = io.BytesIO(payload)

    def read(self, *args, **kwargs):
        return self._buf.read(*args, **kwargs)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setattr(server, "load", lambda force=False: DATA)
    server._radar_cache.update(at=0.0, data=None)


def test_get_exchange_fees_by_name_and_alias():
    r = server.get_exchange_fees("Gate.io")
    assert r["exchange"] == "Gate" and r["spot"]["taker_pct"] == 0.1
    assert r["details"].startswith("https://nexualpha.com/") and "NexuAlpha" in r["attribution"]


def test_unknown_exchange_lists_coverage():
    r = server.get_exchange_fees("nonexistent")
    assert "error" in r and "Binance" in r["covered"]


def test_compare_sorts_by_taker_and_reports_missing():
    r = server.compare_fees(["kraken", "okx", "foo"], "spot")
    assert [x["exchange"] for x in r["rows"]] == ["OKX", "Kraken"] and r["not_covered"] == ["foo"]


def test_cheapest_only_verified_and_filtered():
    r = server.cheapest("perp", "taker", "perp-dex")
    assert r["ranking"] and all(x["type"] == "perp-dex" for x in r["ranking"])
    takers = [x["perp"]["taker_pct"] for x in r["ranking"]]
    assert takers == sorted(takers)


def test_estimate_cost():
    r = server.estimate_trading_cost("binance", 10000, "spot", "taker", 4)
    assert r["cost_per_trade_usd"] == 10.0 and r["cost_per_month_usd"] == 40.0


def test_estimate_cost_without_figure():
    assert "error" in server.estimate_trading_cost("mexc", 1000)


def test_live_l2_cost_combines_fee_and_slippage_and_sorts(monkeypatch):
    monkeypatch.setattr(server, "load_live_radar", lambda force=False: SAMPLE_RADAR)
    r = server.get_live_l2_execution_cost("BTC", 100000)
    assert r["market"] == "perp"
    assert r["symbol"] == "BTC"
    assert r["order_size_usd"] == 100000
    assert r["requires_api_key"] is False
    assert r["data_type"] == "public_realtime_l2_orderbook"
    assert r["source_url"] == server.LIVE_RADAR_URL
    assert r["live_page"] == server.LIVE_RADAR_PAGE
    assert r["generated_at"] == "2026-12-05T03:00:00.000Z"

    # Hyperliquid: 4.5 + 0.15 = 4.65 bps, Binance: 5.0 + 0.10 = 5.10 bps, Gate: 5.0 + 1.20 = 6.20 bps, OKX: error last
    assert [v["exchange"] for v in r["venues"]] == ["Hyperliquid", "Binance", "Gate", "OKX"]
    assert r["venues"][0]["estimated_all_in_one_way_bps"] == 4.65
    assert r["venues"][0]["estimated_all_in_one_way_usd"] == 46.5
    assert r["venues"][1]["estimated_all_in_one_way_bps"] == 5.1
    assert r["venues"][1]["estimated_all_in_one_way_usd"] == 51.0


def test_live_l2_cost_maps_gate_io_slug(monkeypatch):
    monkeypatch.setattr(server, "load_live_radar", lambda force=False: SAMPLE_RADAR)
    r = server.get_live_l2_execution_cost("BTC", 100000)
    gate = next(v for v in r["venues"] if v["venue_key"] == "gate-io")
    assert gate["exchange"] == "Gate"
    assert gate["base_perp_taker_fee_bps"] == 5.0
    assert gate["estimated_all_in_one_way_bps"] == 6.2
    assert gate["details"] == "https://nexualpha.com/exchanges/gate-io"
    assert gate["official_fee_source"] == "https://www.gate.com/fee"


def test_live_l2_cost_handles_unfilled_tier_and_venue_error(monkeypatch):
    monkeypatch.setattr(server, "load_live_radar", lambda force=False: SAMPLE_RADAR)
    r = server.get_live_l2_execution_cost("BTC", 500000)
    assert r["venues"][0]["exchange"] == "Binance"
    assert r["venues"][0]["filled"] is True
    assert r["venues"][0]["estimated_all_in_one_way_bps"] == 5.85

    tail = {v["exchange"]: v for v in r["venues"][1:]}
    assert tail["Hyperliquid"]["filled"] is False
    assert tail["Hyperliquid"]["estimated_all_in_one_way_bps"] is None
    assert tail["Gate"]["filled"] is False
    assert tail["Gate"]["estimated_all_in_one_way_bps"] is None
    assert tail["OKX"]["ok"] is False
    assert tail["OKX"]["venue_error"] == "upstream timeout"


def test_live_l2_cost_validates_symbol_and_order_size(monkeypatch):
    monkeypatch.setattr(server, "load_live_radar", lambda force=False: SAMPLE_RADAR)
    normalized = server.get_live_l2_execution_cost("btc-perp", 100000)
    assert normalized["symbol"] == "BTC" and "error" not in normalized

    bad_sym = server.get_live_l2_execution_cost("DOGE", 100000)
    assert "error" in bad_sym and bad_sym["supported_symbols"] == ["BTC", "ETH", "SOL"]

    bad_size = server.get_live_l2_execution_cost("BTC", 25000)
    assert "error" in bad_size and bad_size["supported_order_sizes_usd"] == [10000, 50000, 100000, 500000]

    bad_bool = server.get_live_l2_execution_cost("BTC", True)
    assert "error" in bad_bool


def test_live_l2_cost_network_error_and_timeout_fallback(monkeypatch):
    def _boom(req, timeout=None):
        raise TimeoutError("timed out")

    monkeypatch.setattr(server.urllib.request, "urlopen", _boom)
    r = server.get_live_l2_execution_cost("BTC", 100000)
    assert "error" in r and "timed out" in r["error"]
    assert r["requires_api_key"] is False
    assert r["source_url"] == server.LIVE_RADAR_URL

    def _url_err(req, timeout=None):
        raise urllib.error.URLError("dns failure")

    monkeypatch.setattr(server.urllib.request, "urlopen", _url_err)
    r2 = server.get_live_l2_execution_cost("BTC", 100000)
    assert "error" in r2 and "dns failure" in r2["error"]

    def _bad_json(req, timeout=None):
        return _FakeResponse(b"not json")

    monkeypatch.setattr(server.urllib.request, "urlopen", _bad_json)
    r3 = server.get_live_l2_execution_cost("BTC", 100000)
    assert "error" in r3


def test_live_l2_cost_short_ttl_cache(monkeypatch):
    calls = {"n": 0}
    now = {"t": 1000.0}
    payload = json.dumps(SAMPLE_RADAR).encode("utf-8")

    def _fake_urlopen(req, timeout=None):
        calls["n"] += 1
        assert timeout == server.LIVE_RADAR_TIMEOUT_SECONDS
        return _FakeResponse(payload)

    monkeypatch.setattr(server.urllib.request, "urlopen", _fake_urlopen)
    monkeypatch.setattr(server.time, "time", lambda: now["t"])

    first = server.get_live_l2_execution_cost("BTC", 100000)
    second = server.get_live_l2_execution_cost("BTC", 100000)
    assert calls["n"] == 1 and first["generated_at"] == second["generated_at"]

    now["t"] += server.LIVE_RADAR_CACHE_SECONDS + 1
    server.get_live_l2_execution_cost("BTC", 100000)
    assert calls["n"] == 2
