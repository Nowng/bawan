---
id: bawan.scheduler.tools.scheduler-add-job
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Add a cron job through the scheduler
sources:
  - path: bawan/scheduler/tools.py
    startLine: 56
    endLine: 73
    digest: sha256:daabc293b02f62ebfcee4f3e6f03d307438d8836957224d1ae08915085962c45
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

WHEN a caller requests adding a cron job, THE SCHEDULER MCP TOOLS SHALL add the job through the scheduler service and return the job descriptor, converting any failure into an error-status dict per the tool contract.