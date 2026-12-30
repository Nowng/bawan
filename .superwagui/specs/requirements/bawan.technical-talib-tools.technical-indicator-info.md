---
id: bawan.technical-talib-tools.technical-indicator-info
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Catalog TA-Lib functions and curated subset
sources:
  - path: bawan/technical/talib_tools.py
    startLine: 273
    endLine: 315
    digest: sha256:7584461a27b6804ee4f722b338fa8be361cf8a8b0aa8aa79207362d02baba278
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

WHEN technical_indicator_info is called, THE TA-LIB INDICATOR ENGINE SHALL return every TA-Lib group and function — optionally filtered to one group — marking which functions are curated for compute with their required inputs, outputs, default parameters, and minimum-bar warmup floor, plus the unified ddof policy; any failure is returned as a status-error payload.