# Derivatives trading fees at ten venues

[NexuAlpha](https://nexualpha.com/rates) · Observed 15 December 2026, 18:42:43 to 18:46:53 UTC

For a hypothetical **USD 10,000 single fill**, the median base-tier taker fee was **USD 5.00**. The ten fees ranged from **USD 3.50 to USD 6.00**. Each venue contributes one observation. The products and eligibility rules differ, so this result describes the sample only.

[中文引用说明](README.zh-Hans.md) · [Observations (CSV)](observations.csv) · [Normalized results (JSON)](results.json) · [Calculation](reproduce.py) · [Checksums](SHA256SUMS)

## How much was the taker fee at each venue?

The table follows the observation file. Fees are in USD equivalent for one fill. At this notional, each basis point costs USD 1.00. Follow a venue name to its source. The CSV also gives the exact endpoint, time and original units.

| Source | Base tier | Product | Maker (USD) | Taker (USD) |
|---|---|---|---:|---:|
| [Bitget](https://www.bitget.com/fee) | VIP 0 | BTCUSDT perpetual | 2.00 | 6.00 |
| [OKX](https://www.okx.com/fees) | Regular | Standard futures | 2.00 | 5.00 |
| [Binance](https://www.binance.com/en/fee/futureFee) | Regular | USDⓈ-M futures (USDT column) | 2.00 | 5.00 |
| [Bybit](https://www.bybit.com/en/help-center/article/Trading-Fee-Structure) | VIP 0 | Perpetual and expiry contracts | 2.00 | 5.50 |
| [HTX](https://www.htx.com/fee/) | Prime 0 | USDT-margined futures (Group 1) | 2.00 | 6.00 |
| [Kraken Pro](https://www.kraken.com/pro/fees) | Tier 1 | Standard linear multi-collateral futures | 2.00 | 5.00 |
| [KuCoin](https://www.kucoin.com/support/48142946141635) | VIP 0 | Standard futures | 2.00 | 6.00 |
| [Hyperliquid](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees) | Tier 0 | Standard perpetuals (excludes HIP-3) | 1.50 | 4.50 |
| [dYdX](https://dydx-ops-rest.kingnodes.com/dydxprotocol/v4/feetiers/perpetual_fee_params) | Tier 1 | v4 perpetuals (dydx-mainnet-1) | 1.00 | 5.00 |
| [Deribit](https://support.deribit.com/hc/en-us/articles/25944746248989-Fees) | Standard | Standard perpetuals and futures (BTC-PERPETUAL cross-check) | 1.50 | 3.50 |

## How to cite this sample

NexuAlpha (2026). [*Derivatives trading fees at ten venues, 15 December 2026*](https://github.com/BestBerlin/crypto-exchange-fees/tree/main/studies/2026-12-15). [BibTeX](citation.bib) · [Citation File Format](CITATION.cff)

When quoting a single fee, include the venue, product, tier, date and underlying source. For the median, retain the ten-venue scope and the USD 10,000 single-fill assumption. Use this dated study link or a permanent link to the exact Git commit. The study has no assigned DOI.

NexuAlpha has commercial relationships with exchanges. The calculation uses published base tiers, with one observation per venue and no adjustment for referral terms.

## Reproduce the result offline

Use Python 3.9 or newer. No dependencies, network access or account are required. From the study folder, run the following command.

```sh
python3 reproduce.py --check
```

This recalculates every row and checks the entire generated JSON byte for byte. To check the original download before editing, run `shasum -a 256 -c SHA256SUMS` where available. The manifest checks file integrity. It cannot establish who distributed the files.

- **observations.csv** is the sole editable data input. Keep it in UTF-8 with its header. The maker and taker columns use the unit in that row.
- **reproduce.py** converts the rates using decimal arithmetic and computes both fees, their difference and the taker summary. Run `python3 reproduce.py --write` on a working copy to replace **results.json** after an intentional edit. The original manifest and published values apply only to the original files.
- **results.json** contains the input digest, the benchmark notional, the summary and the normalized rows. Each row includes the precise observation time and public source references.

## How the calculation works

A maker fill adds liquidity and a taker fill removes it. We use the displayed base rates for one fill at each venue. One basis point (bp) equals 0.01% of traded notional.

| CSV unit | Convert to basis points | Example from the taker column |
|---|---|---|
| fraction | Multiply by 10,000 | Bitget 0.0006 gives 6 bp |
| percent | Multiply by 100 | Bybit 0.0550 gives 5.5 bp |
| ppm | Divide by 100 | dYdX 500 gives 5 bp |
| bps | Use as given | Deribit 3.5 gives 3.5 bp |

**Fee in USD equivalent = traded notional in USD × basis points ÷ 10,000.** For example, Bybit's 5.5 bp taker rate gives USD 5.50. The 2 bp maker rate gives USD 2.00 on the same notional. The difference is USD 3.50. Each figure represents a separate hypothetical fill. The fee currency, contract multiplier and settlement conventions can differ by venue.

The unweighted median is the average of the fifth and sixth sorted taker costs. Both are USD 5.00. No weighting by trading activity, market share or open interest is applied.

## Scope and audit trail

The CSV records the schedule or documentation in `source_url` and the underlying page or endpoint in `evidence_url`. Both fields may point to the same resource. The following locators explain which fields or table columns were used. In both files, maker always precedes taker regardless of source order.

| Venue | Source selection |
|---|---|
| Bitget | BTCUSDT perpetual contract metadata, makerFeeRate and takerFeeRate, matched to VIP 0. |
| OKX | Global Standard futures, regular user. Read standardMakerFee and standardTakerFee from data.normal[0]. |
| Binance | Regular user, USDⓈ-M futures, first USDT maker and taker column. Ignore the BNB discount and other settlement currencies. |
| Bybit | VIP 0 perpetual and expiry contracts. The source lists taker first. Ignore the adjacent spot and options columns. |
| HTX | Prime 0, Group 1. Use umakerRate and utakerRate in data.list[0]. Exclude coin-margined and token-deduction columns. |
| Kraken Pro | Tier 1, standard linear multi-collateral futures. Exclude separate product schedules. |
| KuCoin | VIP 0 futures column. The public XBTUSDTM instrument corroborated the rates. |
| Hyperliquid | Tier 0 standard perpetuals. Read the taker and maker base columns in that order. Exclude HIP-3 and market-specific adjustments. |
| dYdX | Mainnet v4, tier 1 in params.tiers[0]. Read maker_fee_ppm and taker_fee_ppm. The public node confirmed block 118120687 in its response metadata. |
| Deribit | Standard perpetuals and futures row in the fee article, first pair in basis points. BTC-PERPETUAL corroborated the schedule. Block trades are excluded. |

The `observed_utc` values are retrieval times, not dates on which rates took effect. All observations occurred on 16 December in UTC+8. For dYdX, the timestamp is the block-specific check. Its required HTTP header is in `request_header`. Blank cells in this column mean no special block header was used.

Each `evidence_sha256` identifies the captured bytes described by `digest_scope`. Nine hashes cover decoded HTTP bodies, excluding headers. The Binance hash covers the UTF-8 rendered page text from the browser. The original captures are excluded. The offline check verifies the arithmetic and the packaged data only. Public URLs can change, return regional content or stop serving historical blocks. A later fetch may have a different digest even if the rates match.

### Exclusions and earlier editions

This is a historical convenience sample of public derivatives schedules. It excludes spot trading, negotiated fees, promotional rates, token and staking discounts, referral adjustments, funding, spreads, slippage and taxes. Gate's fee page returned HTTP 403 in the check. A comparable Coinbase Advanced tier could not be confirmed without account access. Both venues were omitted. No missing fee was treated as zero. Account eligibility, residence and the chosen instrument can change the rate or product availability.

The [October 2026 fee index](https://nexualpha.com/data/exchange-fee-index) covered 12 venues. The separate [15-venue historical archive on Zenodo](https://zenodo.org/records/24125147) records an as-of date of 7 November 2026. Those earlier materials use percentages and include spot fields. This December sample uses fresh derivatives observations, retains the source units in the CSV and standardizes the results to basis points. It does not establish a time series or a change in any venue's effective fees. The older DOI identifies the archived software release. The [data license](../../LICENSE-DATA) covers the files in `data/`. This sample makes no additional licensing grant for third-party material.
