---
id: bawan.screening.value-api
type: design-decision
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Value-screening API contract (bw_screen_value_*)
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

THE BAUAN SCREENING LAYER SHALL expose the valuation screen as its own LLM-facing API surface named bw_screen_value_*, kept separate from the momentum screen, so a caller can run value screening without loading the momentum rubric and each API can evolve independently.