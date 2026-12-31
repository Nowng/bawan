---
id: bawan.macro.sync.default-db-path
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Resolve the macro cache DB location
sources:
  - path: bawan/macro/sync.py
    startLine: 44
    endLine: 53
    digest: sha256:0aee55a49626c071ed2215cc192e9ec96dfce601a5e37b052596368c767f3610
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

Resolves the macro cache database location: the BAWAN_MACRO_DB environment variable when set, otherwise macro.db under the bawan root (twei deviation D2 replaces twei's hardcoded repo-root twei.db).