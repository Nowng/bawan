---
id: bawan.research-loop.tools.research-loop-list-experiments
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: List ledger experiments
sources:
  - path: bawan/research_loop/tools.py
    startLine: 78
    endLine: 93
    digest: sha256:a20d006d980bc1c9fff2a98ba6189a356163a06c2186ebe0b2b3c23339594d3a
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

WHEN a caller lists experiments, THE LIST-EXPERIMENTS TOOL SHALL return ledger experiments newest first (limit 20 by default), optionally filtered by status (proposed, running, completed, or abandoned) and symbol, with the result count; failures surface as error payloads.