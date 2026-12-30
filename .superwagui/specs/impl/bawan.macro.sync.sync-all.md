---
id: bawan.macro.sync.sync-all
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Sync all requested sources in order
sources:
  - path: bawan/macro/sync.py
    startLine: 245
    endLine: 249
    digest: sha256:dcc241eae2117f012e61520ae71f0ddd2b72cd16b38e195b3e54ad9683004a34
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

Returns the list of per-source report dicts produced by syncing each requested source, or all seven default sources (cbc, securities, ndc, mol, bot, customs, stocks) when no source list is given.