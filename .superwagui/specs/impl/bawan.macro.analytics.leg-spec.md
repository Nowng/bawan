---
id: bawan.macro.analytics.leg-spec
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Normalize a derive leg specification
sources:
  - path: bawan/macro/analytics.py
    startLine: 766
    endLine: 782
    digest: sha256:c8be608222cdc1e4b4821083b88ec8223bf80d5d550bc003f9be39e5c589f2e7
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
---

Normalizes a derive leg dict into (source, code, dims tuple, label), resolving tool-based legs through the tool-leg registry (raising ValueError for unknown tool legs) or reading source/code/dims directly with Table1–Table4 dimension keys.