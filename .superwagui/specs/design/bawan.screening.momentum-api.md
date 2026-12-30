---
id: bawan.screening.momentum-api
type: design-decision
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Momentum-screening API contract (bw_screen_momentum_*)
sources:
  - path: docs/design/2026-12-12-bawan-spec-design.md
    startLine: 83
    endLine: 84
    digest: sha256:72f30416c94bd3f9750331605b5654665f343a4593b928b670edfa8dfcbd70b0
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
---

THE BAUAN SCREENING LAYER SHALL expose the rubric-based momentum screen as its own LLM-facing API surface named bw_screen_momentum_*, separate from the value screen, with the maverick rubric adapted to bawan's TW data source and stock universe, so the two screening strategies stay parallel and independently callable.