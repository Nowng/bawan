---
id: bawan.macro.tools.macro-global-environment
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Report the global macro environment
sources:
  - path: bawan/macro/tools.py
    startLine: 365
    endLine: 371
    digest: sha256:193fe6aadcd3398b271c5ce418c753bf07518b736d8e607df287fd8276acf3e7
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

WHEN a caller requests the global environment, THE GLOBAL ENVIRONMENT TOOL SHALL return US/EU GDP, CPI, and export year-over-year figures, the TW-US rate differential (Fed midpoint minus discount rate), USD/TWD momentum, and spread-widening or weakening-global-demand flags.