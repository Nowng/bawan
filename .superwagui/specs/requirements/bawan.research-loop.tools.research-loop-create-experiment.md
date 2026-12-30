---
id: bawan.research-loop.tools.research-loop-create-experiment
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Create a research experiment
sources:
  - path: bawan/research_loop/tools.py
    startLine: 51
    endLine: 74
    digest: sha256:1984d1ac9a9ff3668ac45ecd297fec69965fa1b4333e2de055109f9825f42a1f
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

WHEN a caller registers a research experiment with a hypothesis, strategy, symbol, date range, and parameters, THE CREATE-EXPERIMENT TOOL SHALL insert it into the ledger, deduplicating on a sha256 signature of hypothesis, strategy, symbol, dates, and sorted parameters JSON — a collision returns duplicate with the existing id and inserts nothing; IF any step raises, THEN it SHALL return an error payload with the exception message.