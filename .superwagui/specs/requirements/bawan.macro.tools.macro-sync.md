---
id: bawan.macro.tools.macro-sync
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Sync macro sources into the local cache
sources:
  - path: bawan/macro/tools.py
    startLine: 195
    endLine: 204
    digest: sha256:13bf5da4b0ee999d46c049444d9f1e3add4bda438a09cac249a19bc310e8ab2b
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

WHEN a caller requests a macro data sync, THE MACRO SYNC TOOL SHALL synchronize the given sources — all seven (cbc, securities, ndc, mol, bot, customs, stocks) by default — into the local SQLite cache with per-source isolation, and return one result row per source.