---
id: bawan.research-loop.tools.research-loop-record-finding
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Record a finding on an experiment
sources:
  - path: bawan/research_loop/tools.py
    startLine: 112
    endLine: 127
    digest: sha256:0020791cf67f25ccd3d9e757173230929e900b8bbae553177432bb6cd2deb072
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

WHEN a caller records a finding, THE RECORD-FINDING TOOL SHALL attach it to the experiment with a kind (hypothesis_test, metric_observation, factor_evaluation, or other), content, and an optional structured metrics payload, and RETURN the finding; IF the experiment does not exist, THEN it SHALL return an experiment-not-found error payload.