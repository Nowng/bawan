---
id: bawan.tech-debt.p4.mypy-enablement
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: 啟用 mypy（platform/＋macro/）
sources:
  - path: pyproject.toml
    startLine: 37
    endLine: 37
    digest: sha256:70b4e09e8d8bbf178501265bd7695242a12b27d8dc95a1fe3caf78d1a7de4f51
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P4-1）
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
    note: Citation 重錨（longrange-price-yfinance 分支）：yfinance 升主依賴（+3 行）令 pyproject.toml 行號位移，[34,34]→[37,37]；內容未變、digest 同。
---

repository SHALL 啟用 mypy（pyproject.toml 加依賴＋配置；dev extras 現只有 pytest/import-linter/ruff）——首批 strict-ish scope 涵蓋 `bawan/platform/` 與 `bawan/macro/`，修到 green 後再評估扩大；不引入 runtime 行為變更。