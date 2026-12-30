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
    startLine: 110
    endLine: 144
    digest: sha256:f3aeda18901c40811b510d74b4533a2569e6a011742b964ca7429dfed16d1300
    certainty: static
  - path: bawan/market_data/mops/health_check.py
    startLine: 147
    endLine: 157
    digest: sha256:3791c154107dffb309afd85590e69c7a5b8cee98311c1a32a922b6f85594659a
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-8）
---

codebase 所有 `# noqa` shall 附 rationale comment——bawan/market_data/mops/health_check.py:121,151 缺理由，其余 52 處已有；補齊為零行為變更。