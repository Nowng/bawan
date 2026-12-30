---
id: bawan.macro.tools.macro-term-structure
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Report the CBC interest-rate term structure
sources:
  - path: bawan/macro/tools.py
    startLine: 319
    endLine: 325
    digest: sha256:3315a53828d6b4f5a75261538f9fba12b8e8b670e51538202d715abfaeb9f65e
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

WHEN a caller requests the interest-rate term structure, THE TERM STRUCTURE TOOL SHALL return CBC curve levels (policy, call, commercial paper, loan, 10-year bond) with the long-short spread and inversion or extreme-compression flags as structured evidence.