---
id: bawan.tech-debt.p1.backtest-forbidden-list
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: backtest layering 契約補真實 forbidden 清單
sources:
  - path: pyproject.toml
    startLine: 110
    endLine: 114
    digest: sha256:9b0e316ec9cce5b5795314bf3ebfed34eb5dea1cf9b952b09cc0e7783ea584ba
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P1-1）
---

import-linter 契約 "Bawan backtest service and tools never import other domains"（pyproject.toml:110-114，現 `forbidden_modules = []`）shall 以 drift-guard 語意生效：forbidden_modules 列舉 backtest 零 edge 之域（market_data、portfolio、macro、research、research_loop、derivatives、briefing、factor、scheduler、evals、chips、analyst——以實作時 import-linter 實際跑為準）；technical/screening/platform 三個刻意 seam 不 forbid（service.py:82、feature_engineering.py:26、service_screener_bridge.py:38、tools.py:67、config.py:25；import-linter 2.17 預設 TYPE_CHECKING import 也計算），以 comment 文件化（house style：screening 契約 "P3c R6" comment 先例）；契約於階段邊界 SHALL KEPT（13 contracts 不退化）。