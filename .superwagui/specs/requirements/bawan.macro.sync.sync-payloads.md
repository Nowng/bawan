---
id: bawan.macro.sync.sync-payloads
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Parse and store fetched payloads per source
sources:
  - path: bawan/macro/sync.py
    startLine: 140
    endLine: 183
    digest: sha256:1e5777d4108b934f74516cb45161af5fb4fb0fc6035d4297c415d49acd447f57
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

WHEN a batch of fetched payloads is synced, THE MACRO SYNC SHALL decode, parse, and store each payload according to its source while keeping the raw payload for later re-parsing, and isolate CBC datasets so one bad dataset is recorded in the errors list without aborting the others, and RETURN the total row count with collected errors.