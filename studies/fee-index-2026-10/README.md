# NexuAlpha Exchange Fee Index · 2026-10

[CSV](fee-index.csv) · [JSON](fee-index.json) · [Citation](CITATION.cff) · [Checksums](SHA256SUMS) · [中文说明](#中文引用说明)

## How many venues are in this sample?

The [website index](https://nexualpha.com/data/exchange-fee-index) contains **12 venues** in this snapshot. Among verified base-tier taker fees, the median was **0.10% for spot** (9 observations) and **0.05% for perpetuals** (11 observations). Each eligible venue counts once in its market. Product checks range from 10 October to 7 November 2026. The edition label identifies the table. Use the product dates for individual rates.

| Market | Checked taker rates | Unverified | Market unavailable | Total rows |
|---|---:|---:|---:|---:|
| Spot | 9 | 2 | 1 | 12 |
| Perpetuals | 11 | 1 | 0 | 12 |

## How should I handle blank fees?

Count distinct `slug` values for venues. The CSV has one header and 12 records. The sample counts in the last three columns repeat on every row. Never sum those columns.

Filter `spot_status` to `checked` and use numeric `spot_taker_pct` values, including any verified zero. The nine values sum to 1.62 percentage points, giving a simple mean of 0.18%. Filling the other three rows with zero would give 0.135%, understating the observed mean by 25%. Two spot rates were unverified and one venue had no spot market in scope. The JSON `statusCodes` object maps each market state to its CSV spelling.

The unit is percent of traded notional. A value of 0.10 means 0.10%, or 10 basis points. Product coverage, contract rules and trader eligibility differ across venues. These observations cannot establish total execution cost or a market-wide average.

## How should I cite this version?

NexuAlpha (2026). *Exchange Fee Index*, edition 2026-10, product checks through 7 November 2026. [Source and attribution](https://nexualpha.com/data/exchange-fee-index) · [Method and licence](https://nexualpha.com/data/methodology).

The CSV and JSON are unchanged copies of the public [CSV export](https://nexualpha.com/data/fee-index.csv) and [JSON export](https://nexualpha.com/data/fee-index.json) retrieved on 15 December 2026 UTC. Both are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Third-party materials retain their own terms. Use the file checksum and a commit permalink to identify the exact bytes. The [15-venue historical table](../../data/) and [10-venue derivatives study](../2026-12-15/) have different samples. NexuAlpha has commercial relationships with exchanges. The figures exclude referral incentives.

## 中文引用说明

[交易所手续费指数](https://nexualpha.com/zh-hans/data/exchange-fee-index) 2026-10 版的这份快照包含 **12 家平台**。CSV 首行为表头，每个平台一行。按 `slug` 去重计数，表中反复出现的样本数只读一次。

现货有 9 个已核验的基础档吃单费率，中位数为 **0.10%**。另外 2 家费率未核实，1 家没有对应市场。永续合约有 11 个已核验值，中位数为 **0.05%**，另 1 家费率未核实。空值应剔除，核验过的零费率应保留。若把现货的 3 个空值都填成零，等权均值会从 0.18% 降至 0.135%，低估 25%。

建议引用 NexuAlpha（2026），《交易所手续费指数》，2026-10 版。各产品核验日期为 2026 年 10 月 10 日至 11 月 7 日。转载时保留[数据来源](https://nexualpha.com/data/exchange-fee-index)、版本号、核验日期和许可。引用具体费率时还需注明产品、基础档等级和交易所原始来源。仓库里的 15 家历史表和 12 月的 10 家衍生品研究另有各自的样本范围。
