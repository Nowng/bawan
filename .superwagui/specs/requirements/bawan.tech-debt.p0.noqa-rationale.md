---
id: bawan.tech-debt.p0.noqa-rationale
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: noqa 補 rationale comment
sources: []
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-8）
---

codebase 所有 `# noqa` shall 附 rationale comment——bawan/market_data/mops/health_check.py:121,151 缺理由，其余 52 處已有；補齊為零行為變更。