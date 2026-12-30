---
id: bawan.derivatives.options.tools.options-iv-surface
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Solve single-day IV surface across strikes
sources:
  - path: bawan/derivatives/options/tools.py
    startLine: 121
    endLine: 141
    digest: sha256:a34d4c46145d43592b433f27ecf33736200f4151da8023965c9ce483b7b66035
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

WHEN a caller supplies a day's option quote rows and the futures price, THE IV SURFACE TOOL SHALL invert IV per row and summarize the surface (ATM, OI-weighted, and mean IV plus strike range), skipping unsolvable rows into a skipped list and returning an error only when no row solves.