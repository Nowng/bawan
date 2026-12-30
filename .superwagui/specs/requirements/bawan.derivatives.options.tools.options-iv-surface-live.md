---
id: bawan.derivatives.options.tools.options-iv-surface-live
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Fetch live TXO IV surface with provenance
sources:
  - path: bawan/derivatives/options/tools.py
    startLine: 145
    endLine: 174
    digest: sha256:77d6fa3029f868820723c95a23e887c1db3b2aa7c66182cf942490347e8e8cc7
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

WHEN a caller requests the live IV surface for a trade date, THE LIVE IV SURFACE TOOL SHALL fetch FinMind TXO settlement prices and TAIFEX underlying futures prices (degrading to put-call parity for the futures price when unavailable), delegate the surface computation, and return the surface plus provenance; missing FinMind rows or an unresolvable futures price yield {"status": "error"}.