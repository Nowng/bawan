---
id: bawan.tech-debt.p0.noqa-rationale
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: noqa 補 rationale comment
sources:
  - path: bawan/market_data/mops/health_check.py
    startLine: 121
    endLine: 121
    digest: sha256:433f443501bdcea256e1bc679e8bd9567e2dce982876ab21754e0b9f359d2039
    certainty: static
  - path: bawan/market_data/mops/health_check.py
    startLine: 151
    endLine: 151
    digest: sha256:433f443501bdcea256e1bc679e8bd9567e2dce982876ab21754e0b9f359d2039
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-8）
---

codebase 所有 `# noqa` shall 附 rationale comment——bawan/market_data/mops/health_check.py:121,151 缺理由，其余 52 處已有；補齊為零行為變更。