# Crypto Exchange Fees

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-bestberlin-crypto-exchange-fees-9dc8af7a/badge.svg)](https://www.tensorblock.co/mcp/servers/github-bestberlin-crypto-exchange-fees-9dc8af7a)

[NexuAlpha](https://nexualpha.com/rates) records base-tier maker and taker fees from exchange schedules. Each observation includes its source and the date we checked it. Choose the sample that matches your question.

| Research question | Source | Coverage |
|---|---|---|
| What would a USD 10,000 derivatives fill have cost on 15 December 2026? | [Study and calculations](studies/2026-12-15/) · [CSV](studies/2026-12-15/observations.csv) · [JSON](studies/2026-12-15/results.json) | 10 venues, one product schedule each. The median taker fee was **USD 5.00** and the range was USD 3.50–6.00. |
| Which historical spot and perpetual fees are available? | [Fee table](#historical-fees-through-7-november-2026) · [CSV](data/exchanges.csv) · [JSON](data/exchanges.json) | 15 venues through 7 November 2026, including 10 with spot and 12 with perpetual rates. |
| How does the website calculate its separate fee index? | [Exchange fee index](https://nexualpha.com/data/exchange-fee-index) · [Methodology](https://nexualpha.com/data/methodology) · [CSV, JSON and citation](studies/fee-index-2026-10/) | The October 2026 edition lists 12 venues. Its taker samples cover 9 spot and 11 perpetual rates. |

The samples differ in scope. Comparing their medians cannot establish a fee change. The December calculation excludes funding, spreads, slippage and discounts. For a broader cost breakdown, see the [trading cost study](https://nexualpha.com/research/fee-cost-study).

## Which source should I cite?

[中文引用说明与计算示例](studies/2026-12-15/README.zh-Hans.md)

- **December observations.** Cite [NexuAlpha, *Derivatives trading fees at ten venues, 15 December 2026*](studies/2026-12-15/). The study includes [BibTeX](studies/2026-12-15/citation.bib), [CFF](studies/2026-12-15/CITATION.cff) and a reproducible calculation. It has no assigned DOI.
- **Historical fee table.** Cite [NexuAlpha, *Crypto exchange fees for 15 venues, checked through 7 November 2026*](CITATION.cff). The original [CSV](https://raw.githubusercontent.com/BestBerlin/crypto-exchange-fees/36bbaea0593061b7f6c8821f66fb2f672310f31c/data/exchanges.csv) and [JSON](https://raw.githubusercontent.com/BestBerlin/crypto-exchange-fees/36bbaea0593061b7f6c8821f66fb2f672310f31c/data/exchanges.json) are pinned to the archived commit. Credit [NexuAlpha](https://nexualpha.com/rates) under [CC BY 4.0](LICENSE-DATA).
- **Archived software.** [BestBerlin, v0.1.0, Zenodo, 11 November 2026](https://doi.org/10.5281/zenodo.24125147) includes the historical data. The [v0.2.0 MCP server](https://github.com/BestBerlin/crypto-exchange-fees/tree/v0.2.0) has a separate software version. Its bundled fee table is unchanged.

The historical data is also available on [Hugging Face](https://huggingface.co/datasets/BestBerlin/crypto-exchange-fees) and [Kaggle](https://www.kaggle.com/datasets/lilixin898/crypto-exchange-trading-fees-official-dated).

## Historical fees through 7 November 2026

Values are percentages of traded notional at the base tier, before VIP or token discounts. A dash indicates a missing or inapplicable rate. Exclude it from calculations. The date in each row records when we read the source.

<!-- TABLE:START -->
_Data as of 2026-11-07._

| Exchange | Type | Spot maker | Spot taker | Perp maker | Perp taker | Verified | Source |
|---|---|---|---|---|---|---|---|
| [Backpack](https://nexualpha.com/exchanges/backpack) | CEX | 0.08% | 0.1% | 0.02% | 0.05% | 2026-11-07 | [official](https://backpack.exchange/fees) |
| [Binance](https://nexualpha.com/exchanges/binance) | CEX | 0.1% | 0.1% | 0.02% | 0.05% | 2026-11-07 | [official](https://www.binance.com/en/fee/schedule) |
| [Bitget](https://nexualpha.com/exchanges/bitget) | CEX | 0.1% | 0.1% | 0.02% | 0.06% | 2026-11-07 | [official](https://www.bitget.com/support/articles/12560603892734) |
| [Bybit](https://nexualpha.com/exchanges/bybit) | CEX | 0.1% | 0.1% | 0.02% | 0.055% | 2026-11-07 | [official](https://www.bybit.com/en/help-center/article/Trading-Fee-Structure) |
| [Deribit](https://nexualpha.com/exchanges/deribit) | CEX | 0.02% | 0.05% | 0.015% | 0.035% | 2026-10-10 | [official](https://www.deribit.com/api/v2/public/get_instruments?currency=USDC&kind=future) |
| [dYdX](https://nexualpha.com/exchanges/dydx) | Perp DEX | — | — | 0.01% | 0.05% | 2026-10-10 | [official](https://docs.dydx.xyz/concepts/trading/rewards) |
| [Gate](https://nexualpha.com/exchanges/gate-io) | CEX | 0.1% | 0.1% | 0.02% | 0.05% | 2026-11-07 | [official](https://www.gate.com/fee) |
| [HTX](https://nexualpha.com/exchanges/htx) | CEX | 0.2% | 0.2% | 0.02% | 0.06% | 2026-11-07 | [official](https://www.htx.com/fee/) |
| [Hyperliquid](https://nexualpha.com/exchanges/hyperliquid) | Perp DEX | 0.04% | 0.07% | 0.015% | 0.045% | 2026-11-07 | [official](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees) |
| [Kraken](https://nexualpha.com/exchanges/kraken) | CEX | 0.4% | 0.8% | 0.02% | 0.05% | 2026-11-07 | [official](https://www.kraken.com/pro/fees) |
| [KuCoin](https://nexualpha.com/exchanges/kucoin) | CEX | — | — | 0.02% | 0.06% | 2026-10-10 | [official](https://www.kucoin.com/vip/level) |
| [OKX](https://nexualpha.com/exchanges/okx) | CEX | 0.08% | 0.1% | 0.02% | 0.05% | 2026-11-07 | [official](https://www.okx.com/fees) |
| [Uniswap](https://nexualpha.com/exchanges/uniswap) | DEX | — | — | — | — | 2026-10-08 | [official](https://support.uniswap.org/hc/en-us/articles/20131678274957-What-fees-do-I-pay-on-Uniswap) |
| [Coinbase](https://nexualpha.com/exchanges/coinbase) | CEX | — | — | — | — | unverifiable (2026-10-08) | [official](https://help.coinbase.com/en/coinbase/trading-and-funding/advanced-trade/advanced-trade-fees) |
| MEXC | CEX | — | — | — | — | unverifiable (2026-11-07) | [official](https://www.mexc.com/fee) |
<!-- TABLE:END -->

## Use the historical data

The following examples load the archived table. Keep the review date and source with each quoted rate.

```bash
curl -s https://raw.githubusercontent.com/BestBerlin/crypto-exchange-fees/36bbaea0593061b7f6c8821f66fb2f672310f31c/data/exchanges.json
```

```python
import json, urllib.request
url = "https://raw.githubusercontent.com/BestBerlin/crypto-exchange-fees/36bbaea0593061b7f6c8821f66fb2f672310f31c/data/exchanges.json"
data = json.load(urllib.request.urlopen(url, timeout=15))
for row in data["exchanges"]:
    rate = row["fees"]["spot"]["taker_pct"]
    if rate is not None:
        print(row["name"], f"{rate}%", row["verified_on"], row["sources"][0])
```

## MCP server (for Claude, ChatGPT, Cursor and other AI agents)

The fee tools read `data/exchanges.json`. The December study is a separate download. Include the product, fee tier and source date when reporting a result. Requires [uv](https://docs.astral.sh/uv/).

```json
{
  "mcpServers": {
    "crypto-exchange-fees": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/BestBerlin/crypto-exchange-fees", "crypto-exchange-fees-mcp"]
    }
  }
}
```

Tools:
- **Official fee schedule (offline-capable)**: `list_exchanges`, `get_exchange_fees`, `compare_fees`, `cheapest`, `estimate_trading_cost`. These read the dated fee table from this repository (cached 6 hours) and fall back to a bundled copy offline. Every answer carries the official source URL and the date it was read.
- **Optional live L2 orderbook slippage (read-only, no API key)**: `get_live_l2_execution_cost(symbol="BTC", order_size_usd=100000)`. Reads NexuAlpha's public real-time L2 perpetual orderbook snapshot (`BTC`, `ETH`, `SOL` at `$10k`, `$50k`, `$100k`, or `$500k` across Binance, OKX, Bybit, Bitget, Gate, and Hyperliquid) and combines measured slippage with verified base-tier perpetual taker fees to estimate one-way all-in execution cost in bps and USD. Cached 30 seconds; returns a structured error if offline without affecting the five fee-table tools.

## Fields

| Field | Meaning |
|---|---|
| `fees.spot` / `fees.perp` | `maker_pct`, `taker_pct` (percent) and the note quoting the official page |
| `status` | `verified` = read from an official page; `unverifiable` = the official page showed no base-tier table |
| `verified_on` | date the official page was read |
| `fee_discount` | token-based discounts stated on the official page, if any |
| `sources` | official URLs the figures were read from |

## Live public market-data feeds

Headline fee tables cover only one part of real execution cost; orderbook depth, bid-ask spread, and perpetual funding rates also affect net trading outcomes. The following public, read-only NexuAlpha monitors complement this static dataset (no login or API key required):

- **6-exchange perpetual L2 slippage & all-in execution cost radar** (backing `get_live_l2_execution_cost`): <https://nexualpha.com/calculator#real-cost-radar>
- **Tokenized stocks live bid/ask spread radar**: <https://nexualpha.com/tokenized-stocks#spread-radar>
- **Perpetual funding rates & net arbitrage monitor**: <https://nexualpha.com/funding-rates#funding-net-arb>

## Method and limits

Figures are read from each exchange's public fee page or official help article and re-checked periodically. Fees can differ by region, account type, trading pair and promotion; always confirm on the exchange's own page before trading. This is not financial advice. Corrections are welcome as issues or pull requests with an official source link.

Maintained by [NexuAlpha](https://nexualpha.com/rates), which compares exchange fees, account conditions and security controls. Full methodology: <https://nexualpha.com/methodology>.

## License

The files in `data/` use [CC BY 4.0](LICENSE-DATA). Please credit [NexuAlpha](https://nexualpha.com/rates) and link to the source. Code uses the [MIT license](LICENSE). The December study makes no additional licensing grant for third-party material.
