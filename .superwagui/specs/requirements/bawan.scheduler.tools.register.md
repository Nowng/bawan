---
id: bawan.scheduler.tools.register
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register scheduler tools with availability contract
sources:
  - path: bawan/scheduler/tools.py
    startLine: 119
    endLine: 142
    digest: sha256:a6402ebd8fa0a99c73b3926230d679e7058bc630fb8817a56b7352d0222c49b5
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

WHEN the scheduler tools are registered, THE SCHEDULER MCP TOOLS SHALL register all four tools with honest read-only/destructive annotations if APScheduler is available; otherwise they SHALL register zero tools and log a single warning rather than raise.