---
id: bawan.scheduler.tools.scheduler-run-now
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Run a scheduled job's task immediately
sources:
  - path: bawan/scheduler/tools.py
    startLine: 103
    endLine: 116
    digest: sha256:361a8c4bff737c514ab8be5bad5c03280edff97b5c34f20342d6b4023f5647af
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

WHEN a caller runs a job immediately, THE SCHEDULER MCP TOOLS SHALL execute the job's task synchronously outside the schedule and map the outcome to a success payload carrying the task result, or an error-status dict when the task fails or the job is missing.