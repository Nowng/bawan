---
id: bawan.macro.sync.sync-source
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Sync one source with per-source isolation
sources:
  - path: bawan/macro/sync.py
    startLine: 220
    endLine: 244
    digest: sha256:0bb76cb3e8776390fa4236f9c3b3f59cdc68ff267b0dfcdac517283c585e9119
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

WHEN a single source is synced, THE MACRO SYNC SHALL fetch, parse, and store it under a sync_log record, and IF any step fails, THEN record an error status and return a report dict without raising, so per-source isolation keeps one failing source from blocking the others.