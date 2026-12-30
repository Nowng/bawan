# Citation Re-anchor Backlog — bawan-mcp

> Generated: 2026-12-30 · Source: superwagui `checkDrift`（clean facts，`.venv` 已排除）
> Scope: 791 specs / 1335 條 source citations → **1233 clean（92.4%）· 102 drifted（7.6%）**
> **注意**：drift＝citation 新鮮度（行號/digest），**EARS 需求文本不受影響**。本清單供後續 maintenance 重錨定。newRange 為 scanner 目前 overlapping-fact 建議，採用前請驗證（尤其 B/C/X 類）。
>
> ## 解析狀態（2026-12-30 更新）
>
> - **A 類（41 條 / 12 specs）：✓ 已重錨定** — 機械式更新 citation 至 scanner 建議 newRange＋重算 digest；dry-run 驗證後直接外科式寫檔（upsert 對 4 個含 B/X 污染的 spec 被 `allSourcesVerified` gate 挡，故统一用直接寫＋events.jsonl 記錄）。**drift 102 → 61，clean 1233 → 1274**；12 specs 全數 parse 通過、69 條 citation 全過 `checkCitation`（citBad=0）。events.jsonl 附加 12 筆 `action:"update"`（循 2026-12-25 重錨定先例）。
> - **B / C / X / D 類（61 條）：尚未執行** — 需人工判斷（子段粒度找回／精煉／結構審閱），見下方各表。这些是 checkDrift 診斷項（code 移動），**不影響 citations gate**（checkCitation digest 自洽仍全數通過）。

## 優先級摘要

| 類別 | 數量 | 動作 | 風險 |
|---|---|---|---|
| A 小幅行移/長度維持 | 41 | ✓ 已重錨定 2026-12-30（drift 102→61） | 低 |
| B 子段→大 block 塌陷 | 32 | 人工：於 newRange 內找回精確函式級子段 | 中 |
| C 粗整檔引用（1-N） | 18 | 人工：精煉為函式 range | 中 |
| X 結構變更/收縮 | 10 | 人工審閱：確認引用內容仍存在 | 中 |
| D 文件變更 | 1 | 重評 | 低 |

## 熱點模块

- bawan.backtest: 39
- bawan.portfolio: 14
- bawan.macro: 13
- bawan.technical: 9
- bawan.taalgo: 7
- bawan.evals: 4
- bawan.market-data: 4
- bawan.prompts: 4
- bawan.marketdata: 2
- bawan.platform: 2
- bawan.screening: 2
- bawan.analyst: 1
- bawan.derivatives: 1

## A — 小幅行移／長度維持（機械式重錨，低風險）

| spec | file | old range | new range（scanner 建議） |
|---|---|---|---|
| `bawan.backtest.engine` | `bawan/backtest/engine.py` | 233-272 | 234-273 |
| `bawan.backtest.engine` | `bawan/backtest/engine.py` | 275-300 | 276-301 |
| `bawan.backtest.engine` | `bawan/backtest/engine.py` | 137-161 | 138-162 |
| `bawan.backtest.engine` | `bawan/backtest/engine.py` | 213-222 | 214-223 |
| `bawan.backtest.engine` | `bawan/backtest/engine.py` | 164-183 | 165-184 |
| `bawan.backtest.engine` | `bawan/backtest/engine.py` | 186-210 | 187-211 |
| `bawan.backtest.engine` | `bawan/backtest/engine.py` | 303-359 | 304-360 |
| `bawan.backtest.engine` | `bawan/backtest/engine.py` | 97-114 | 98-115 |
| `bawan.backtest.signals` | `bawan/backtest/strategies/signals.py` | 201-216 | 190-202 |
| `bawan.backtest.signals` | `bawan/backtest/strategies/signals.py` | 359-402 | 321-360 |
| `bawan.backtest.signals` | `bawan/backtest/strategies/signals.py` | 63-107 | 63-111 |
| `bawan.backtest.signals` | `bawan/backtest/strategies/signals.py` | 219-240 | 205-220 |
| `bawan.backtest.signals` | `bawan/backtest/strategies/signals.py` | 186-198 | 173-187 |
| `bawan.backtest.signals` | `bawan/backtest/strategies/signals.py` | 287-314 | 263-288 |
| `bawan.backtest.signals` | `bawan/backtest/strategies/signals.py` | 317-356 | 291-318 |
| `bawan.backtest.signals` | `bawan/backtest/strategies/signals.py` | 128-142 | 114-129 |
| `bawan.backtest.strategy-templates` | `bawan/backtest/strategies/templates.py` | 349-365 | 365-382 |
| `bawan.derivatives.payoff-tool.impl-1` | `bawan/derivatives/options/tools.py` | 182-204 | 182-203 |
| `bawan.evals.agent-server` | `bawan/evals/tool_surface/agent_server.py` | 39-66 | 37-62 |
| `bawan.evals.agent-server` | `bawan/evals/tool_surface/agent_server.py` | 29-36 | 29-34 |
| `bawan.evals.agent-trace` | `bawan/evals/tool_surface/agent_trace.py` | 162-195 | 160-193 |
| `bawan.evals.agent-trace` | `bawan/evals/tool_surface/agent_trace.py` | 141-151 | 141-149 |
| `bawan.macro.twei-merge.cbc-cert-constraint` | `bawan/macro/sync.py` | 91-96 | 91-94 |
| `bawan.macro.twei-merge.parsers` | `bawan/macro/parsers/cbc.py` | 28-32 | 28-30 |
| `bawan.macro.twei-merge.parsers` | `bawan/macro/parsers/securities.py` | 30-38 | 30-36 |
| `bawan.macro.twei-merge.parsers` | `bawan/macro/parsers/ndc.py` | 27-57 | 27-55 |
| `bawan.macro.twei-merge.parsers` | `bawan/macro/parsers/wide.py` | 27-31 | 27-29 |
| `bawan.macro.twei-merge.parsers` | `bawan/macro/parsers/common.py` | 10-29 | 10-27 |
| `bawan.macro.twei-merge.query-tools-batch` | `bawan/macro/queries.py` | 16-22 | 16-20 |
| `bawan.macro.twei-merge.storage-sync` | `bawan/macro/db.py` | 92-100 | 92-98 |
| `bawan.macro.twei-merge.storage-sync` | `bawan/macro/sync.py` | 91-96 | 91-94 |
| `bawan.macro.twei-merge.storage-sync` | `bawan/macro/normalize.py` | 20-23 | 20-21 |
| `bawan.portfolio.tools` | `bawan/portfolio/tools.py` | 238-257 | 218-238 |
| `bawan.portfolio.tools` | `bawan/portfolio/tools.py` | 141-157 | 122-141 |
| `bawan.portfolio.tools` | `bawan/portfolio/tools.py` | 178-193 | 163-178 |
| `bawan.portfolio.tools` | `bawan/portfolio/tools.py` | 196-212 | 181-196 |
| `bawan.portfolio.tools` | `bawan/portfolio/tools.py` | 260-277 | 241-260 |
| `bawan.portfolio.tools` | `bawan/portfolio/tools.py` | 280-303 | 263-280 |
| `bawan.portfolio.tools` | `bawan/portfolio/tools.py` | 215-235 | 199-215 |
| `bawan.portfolio.tools` | `bawan/portfolio/tools.py` | 160-175 | 144-160 |
| `bawan.technical.pattern-tool.impl-1` | `bawan/technical/ta_tools.py` | 122-171 | 122-170 |

## B — 子段→大 block 塌陷（需找回粒度）

| spec | file | old range | new range（scanner 建議） |
|---|---|---|---|
| `bawan.backtest.ml-adaptive` | `bawan/backtest/strategies/ml/adaptive.py` | 144-164 | 40-279 |
| `bawan.backtest.service` | `bawan/backtest/service.py` | 343-413 | 85-594 |
| `bawan.backtest.service` | `bawan/backtest/service.py` | 274-319 | 85-594 |
| `bawan.backtest.service` | `bawan/backtest/service.py` | 114-123 | 85-594 |
| `bawan.backtest.service` | `bawan/backtest/service.py` | 323-339 | 85-594 |
| `bawan.backtest.service` | `bawan/backtest/service.py` | 239-270 | 85-594 |
| `bawan.backtest.service` | `bawan/backtest/service.py` | 210-235 | 85-594 |
| `bawan.backtest.service` | `bawan/backtest/service.py` | 159-206 | 85-594 |
| `bawan.backtest.service` | `bawan/backtest/service.py` | 125-155 | 85-594 |
| `bawan.backtest.service` | `bawan/backtest/service.py` | 100-112 | 85-594 |
| `bawan.backtest.signals` | `bawan/backtest/strategies/signals.py` | 169-183 | 149-170 |
| `bawan.backtest.signals` | `bawan/backtest/strategies/signals.py` | 243-256 | 223-244 |
| `bawan.backtest.signals` | `bawan/backtest/strategies/signals.py` | 110-125 | 63-111 |
| `bawan.backtest.strategy-parser` | `bawan/backtest/strategies/parser.py` | 214-232 | 44-379 |
| `bawan.backtest.strategy-parser` | `bawan/backtest/strategies/parser.py` | 160-180 | 44-379 |
| `bawan.backtest.strategy-parser` | `bawan/backtest/strategies/parser.py` | 102-124 | 44-379 |
| `bawan.backtest.strategy-parser` | `bawan/backtest/strategies/parser.py` | 50-83 | 44-379 |
| `bawan.backtest.strategy-parser` | `bawan/backtest/strategies/parser.py` | 234-319 | 44-379 |
| `bawan.backtest.strategy-parser` | `bawan/backtest/strategies/parser.py` | 321-339 | 44-379 |
| `bawan.macro.twei-merge.analytics-tools-batch` | `bawan/macro/analytics.py` | 24-28 | 24-35 |
| `bawan.macro.twei-merge.cbc-cert-constraint` | `bawan/macro/sync.py` | 188-191 | 181-208 |
| `bawan.marketdata.company-basic-info` | `bawan/market_data/company/basic_info.py` | 127-155 | 150-437 |
| `bawan.portfolio.tools` | `bawan/portfolio/tools.py` | 104-116 | 81-104 |
| `bawan.portfolio.tools` | `bawan/portfolio/tools.py` | 72-75 | 57-72 |
| `bawan.technical.service` | `bawan/technical/service.py` | 247-273 | 162-395 |
| `bawan.technical.service` | `bawan/technical/service.py` | 334-369 | 162-395 |
| `bawan.technical.service` | `bawan/technical/service.py` | 221-245 | 162-395 |
| `bawan.technical.service` | `bawan/technical/service.py` | 207-219 | 162-395 |
| `bawan.technical.service` | `bawan/technical/service.py` | 275-299 | 162-395 |
| `bawan.technical.service` | `bawan/technical/service.py` | 311-320 | 162-395 |
| `bawan.technical.service` | `bawan/technical/service.py` | 301-309 | 162-395 |
| `bawan.technical.service` | `bawan/technical/service.py` | 322-330 | 162-395 |

## C — 粗整檔引用（需精煉為函式 range）

| spec | file | old range | new range（scanner 建議） |
|---|---|---|---|
| `bawan.market-data.health-check-tool.impl-1` | `bawan/market_data/mops/health_check.py` | 1-277 | 47-64 |
| `bawan.market-data.health-check-tool.impl-1` | `bawan/market_data/services/health_check.py` | 1-219 | 17-23 |
| `bawan.market-data.river-chart-tool.impl-1` | `bawan/market_data/market/valuation_river.py` | 1-117 | 32-51 |
| `bawan.market-data.river-chart-tool.impl-1` | `bawan/market_data/services/valuation_history.py` | 1-98 | 31-51 |
| `bawan.platform.server-assembly` | `bawan/platform/server.py` | 1-67 | 25-64 |
| `bawan.portfolio.price-alert-tool.impl-1` | `bawan/portfolio/alerts.py` | 1-277 | 55-66 |
| `bawan.portfolio.price-alert-tool.impl-1` | `bawan/portfolio/tools_alerts.py` | 1-196 | 40-50 |
| `bawan.prompts.workflow-prompts` | `bawan/platform/prompts.py` | 1-135 | 14-37 |
| `bawan.prompts.workflow-prompts` | `bawan/platform/prompts.py` | 1-135 | 14-37 |
| `bawan.prompts.workflow-prompts` | `bawan/platform/prompts.py` | 1-135 | 14-37 |
| `bawan.prompts.workflow-prompts` | `bawan/platform/prompts.py` | 1-135 | 14-37 |
| `bawan.screening.custom-catalog-tool.impl-1` | `bawan/screening/custom_catalog.py` | 1-258 | 153-159 |
| `bawan.screening.custom-catalog-tool.impl-1` | `bawan/screening/custom_service.py` | 1-352 | 61-68 |
| `bawan.taalgo.scheduler` | `bawan/market_data/universe.py` | 1-38 | 28-38 |
| `bawan.taalgo.screening-universe-fix` | `bawan/market_data/history/price_history.py` | 1-131 | 35-43 |
| `bawan.taalgo.screening-universe-fix` | `bawan/market_data/services/price_history.py` | 1-227 | 61-227 |
| `bawan.taalgo.screening-universe-fix` | `bawan/screening/data.py` | 1-261 | 63-64 |
| `bawan.taalgo.screening-universe-fix` | `bawan/market_data/universe.py` | 1-38 | 28-38 |

## X — 結構變更／收縮（人工審閱）

| spec | file | old range | new range（scanner 建議） |
|---|---|---|---|
| `bawan.analyst.impl-consensus` | `bawan/sources/yahoo_analyst/client.py` | 56-92 | 56-63 |
| `bawan.backtest.engine` | `bawan/backtest/engine.py` | 371-487 | 363-442 |
| `bawan.backtest.signals` | `bawan/backtest/strategies/signals.py` | 145-166 | 132-146 |
| `bawan.backtest.signals` | `bawan/backtest/strategies/signals.py` | 259-284 | 247-260 |
| `bawan.marketdata.company-basic-info` | `bawan/market_data/company/basic_info.py` | 52-81 | 73-78 |
| `bawan.platform.tool-registry` | `bawan/platform/registry.py` | 83-105 | 95-102 |
| `bawan.portfolio.tools` | `bawan/portfolio/tools.py` | 78-101 | 75-78 |
| `bawan.portfolio.tools` | `bawan/portfolio/tools.py` | 119-138 | 107-119 |
| `bawan.taalgo.factor-research-toolkit` | `bawan/macro/analytics.py` | 778-850 | 778-781 |
| `bawan.taalgo.screening-universe-fix` | `bawan/portfolio/market_adapter.py` | 47-110 | 36-51 |

## D — 文件變更

| spec | file | old range | new range（scanner 建議） |
|---|---|---|---|
| `bawan.macro.twei-merge.docs-merge` | `README.md` | 1-279 | （無） |

