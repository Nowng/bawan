---
id: bawan.macro.analytics.global-environment
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build the global-environment dashboard
sources:
  - path: bawan/macro/analytics.py
    startLine: 662
    endLine: 745
    digest: sha256:c0de7cabb044787225fb2a28bb53d489f426970ebd570f962279889e5dafef5f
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

WHEN a caller requests the global environment, THE GLOBAL-ENVIRONMENT DASHBOARD SHALL report US and euro-area GDP, CPI, and export growth, the yearly-aligned Taipei–US rate differential (central-policy discount rate year-end value minus the US federal funds target, range midpoints), and USD/TWD, emitting heuristic signals for a widening or narrowing rate gap and for global demand accelerating or decelerating when both US and euro export growth share a sign. bot-sourced legs are annual (2022 onward) and directional only; missing indicators land in errors.