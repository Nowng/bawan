---
id: bawan.tech-debt.p0.noqa-rationale
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: noqa 補 rationale comment
sources:
  - path: bawan/market_data/mops/health_check.py
    startLine: 112
    endLine: 146
    digest: sha256:c4992923f86b0ce1ba1818d79231a748aab00198251347337b2af31955acf39c
    certainty: static
  - path: bawan/market_data/mops/health_check.py
    startLine: 149
    endLine: 159
    digest: sha256:d2ec18eb0df12cba9c349dd8cecef364372c56a281f7edd48a4823f0eb06fb31
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-8）
  - at: 2026-12-31
    by: Nowng
    action: transition
    note: T1–T16 實作完成、結果與設計一致；Nowng 裁示轉入審查隊列
  - at: 2026-12-31
    by: Nowng
    action: transition
    note: 全量驗證綠（pytest 3727 passed、lint-imports 13 KEPT、ruff clean、mypy 0
      errors、citations 808/808、drift 0）；Nowng 裁示 confirm 2026-12-31
---

codebase 所有 `# noqa` shall 附 rationale comment——bawan/market_data/mops/health_check.py:121,151 缺理由，其余 52 處已有；補齊為零行為變更。