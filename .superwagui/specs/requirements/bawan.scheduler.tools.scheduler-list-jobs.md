---
id: bawan.scheduler.tools.scheduler-list-jobs
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: List all scheduled jobs
sources:
  - path: bawan/scheduler/tools.py
    startLine: 77
    endLine: 85
    digest: sha256:232f04253e325ee0a06fa696255ee038d21c6dc6ddbae4525618950632704420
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

WHEN a caller lists scheduled jobs, THE SCHEDULER MCP TOOLS SHALL return every job with its status, last-run, and last-error fields plus a count, converting any failure into an error-status dict.