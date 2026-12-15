# 10 家交易平台的衍生品手续费如何比较？

[English study](README.md) · [原始费率 CSV](observations.csv) · [统一口径 JSON](results.json) · [计算脚本](reproduce.py)

NexuAlpha 在 2026 年 12 月 15 日 18:42:43 至 18:46:53 UTC 核对了 10 家平台的衍生品基础费率。按每家各成交一笔等值 10,000 美元的订单计算，**吃单手续费中位数为 5.00 美元，最低 3.50 美元，最高 6.00 美元**。每家权重相同。这组数字只描述样本中的单次成交，未计入资金费、买卖价差、滑点、税费或优惠。

## 如何复算单笔手续费？

先把费率换算为基点。1 个基点等于 0.01%。单笔手续费的美元等值为成交名义金额乘以费率基点，再除以 10,000。

以 [Bybit 公布的费率表](https://www.bybit.com/en/help-center/article/Trading-Fee-Structure) 为例，采样时 VIP 0 的永续及到期合约吃单费率为 0.055%，即 5.5 个基点。名义金额为 10,000 美元时，吃单手续费为 5.50 美元。同等金额按 0.02% 的挂单费率成交，手续费为 2.00 美元。两种成交方式分别计算。实际结算币种、合约规格和账户适用条件可能不同。

[逐平台明细](README.md#how-much-was-the-taker-fee-at-each-venue)列出了产品、等级及来源。CSV 保留原单位，包含小数、百分数、百万分率和基点。请先转换单位，再比较不同平台。使用 Python 3.9 或更新版本，在本目录运行 `python3 reproduce.py --check` 可离线复算并核对结果文件。

## 应该引用哪个版本？

- **本次 10 家衍生品样本**可引用 NexuAlpha（2026），[《Derivatives trading fees at ten venues, 15 December 2026》](https://github.com/BestBerlin/crypto-exchange-fees/tree/main/studies/2026-12-15)。可下载 [BibTeX](citation.bib) 或 [CFF](CITATION.cff)。本样本没有单独的 DOI。
- **历史 15 家费率表**截至 2026 年 11 月 7 日，其中 10 家有现货费率，12 家有永续费率。[固定版本的数据文件](https://github.com/BestBerlin/crypto-exchange-fees/tree/36bbaea0593061b7f6c8821f66fb2f672310f31c/data)按百分数记录。使用时按[数据许可](../../LICENSE-DATA)标注 [NexuAlpha](https://nexualpha.com/rates)。[Zenodo DOI](https://doi.org/10.5281/zenodo.24125147) 对应包含这份数据的 v0.1.0 软件归档。
- **网站费率指数**的[2026 年 10 月版](https://nexualpha.com/data/exchange-fee-index)覆盖 12 家平台，现货与永续各有 9 家和 11 家可核对吃单费率。三份样本的产品和覆盖范围不同，不能用它们的中位数推断费率走势。

引用单个平台时，请保留产品、等级、采样日期和原始来源。引用中位数时，请注明样本量、单笔成交金额及等权口径。采样时间只表示读取时间。平台可能因地区、账户及产品而采用不同费率。NexuAlpha 与部分交易平台有商业合作，计算中未计入推广优惠。
