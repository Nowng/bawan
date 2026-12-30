---
id: bawan.derivatives.options.tools.options-greeks
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute Black-76 analytic Greeks
sources:
  - path: bawan/derivatives/options/tools.py
    startLine: 92
    endLine: 117
    digest: sha256:ee2e3bd690bb5495feacce43be632eaef256e85c0ec6223fb3d4e393fee983fe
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

WHEN a caller supplies futures price, strike, expiry, and volatility, THE OPTIONS GREEKS TOOL SHALL return the analytic Black-76 delta, gamma, vega (per 1.00 volatility), theta (annualized), and theoretical price; any failure is returned as {"status": "error"}.