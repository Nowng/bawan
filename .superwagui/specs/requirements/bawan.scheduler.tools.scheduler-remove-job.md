---
id: bawan.scheduler.tools.scheduler-remove-job
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Remove a scheduled job by name
sources:
  - path: bawan/scheduler/tools.py
    startLine: 89
    endLine: 99
    digest: sha256:0e4539712702016d92a1f7785a598050c94d5533ff68513b2b107efd080acd13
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

WHEN a caller removes a scheduled job by name, THE SCHEDULER MCP TOOLS SHALL delete it through the scheduler service and return the removal result, or an error-status dict when the job does not exist or removal fails.