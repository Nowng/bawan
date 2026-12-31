---
id: bawan.tech-debt.p1.backtest-forbidden-list
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: backtest layering 契約補真實 forbidden 清單
sources:
  - path: pyproject.toml
    startLine: 125
    endLine: 149
    digest: sha256:295162fb8e25f6bc3f7584c49e50afaa4ef96993540c72ada86f0a6eee95616d
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P1-1）
  - at: 2026-12-30
    by: agent
    action: edit
    note: 實作（T8）：forbidden 清單以 import-linter 實際跑為準——market_data 經 TYPE_CHECKING
      seam（service.py:82 → technical.price_adapter:31）傳遞可達、無法 forbid，剔除；實列 11
      域；seam 以 pyproject comment 文件化；13 contracts KEPT。citations 重錨 [110,134]。
  - at: 2026-12-31
    by: Nowng
    action: transition
    note: T1–T16 實作完成、結果與設計一致；Nowng 裁示轉入審查隊列
  - at: 2026-12-31
    by: Nowng
    action: transition
    note: 全量驗證綠（pytest 3727 passed、lint-imports 13 KEPT、ruff clean、mypy 0
      errors、citations 808/808、drift 0）；Nowng 裁示 confirm 2026-12-31
  - at: 2026-12-31
    by: agent
    action: edit
    note: Citation 重錨（longrange-price-yfinance 分支）：yfinance 升主依賴（+3 行）與 market_data extra 移除（−1 行）令 pyproject.toml 行號位移，[123,147]→[125,149]；內容未變、digest 同。
---

import-linter 契約 "Bawan backtest service and tools never import other domains"（pyproject.toml:110-114，現 `forbidden_modules = []`）shall 以 drift-guard 語意生效：forbidden_modules 列舉 backtest 零 edge 之域（market_data、portfolio、macro、research、research_loop、derivatives、briefing、factor、scheduler、evals、chips、analyst——以實作時 import-linter 實際跑為準）；technical/screening/platform 三個刻意 seam 不 forbid（service.py:82、feature_engineering.py:26、service_screener_bridge.py:44、tools.py:67、config.py:25；import-linter 2.17 預設 TYPE_CHECKING import 也計算），以 comment 文件化（house style：screening 契約 "P3c R6" comment 先例）；契約於階段邊界 SHALL KEPT（13 contracts 不退化）。