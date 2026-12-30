---
id: bawan.macro.tools.macro-describe-indicator
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Describe one indicator with observation counts
sources:
  - path: bawan/macro/tools.py
    startLine: 230
    endLine: 239
    digest: sha256:db31833161a0d9c571ebd6194e13d733d50311e5bb723cb9da3970db81af6d69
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

WHEN a caller describes a single indicator, THE INDICATOR DESCRIBE TOOL SHALL return its full metadata (unit, frequency, dimensions, observation start and end) enriched with obs_count and obs_non_null, or None when the indicator does not exist.