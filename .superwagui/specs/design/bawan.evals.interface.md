---
id: bawan.evals.interface
type: design-decision
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Agent-eval interface (bawan-bundled)
sources:
  - path: docs/design/2026-12-12-bawan-spec-design.md
    startLine: 131
    endLine: 136
    digest: sha256:102f3ca0a7a7bff56e525a44951aad2eefb405743db16034d55e94b577b1c8a2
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

THE BAUAN PLATFORM SHALL define its agent-eval interface in-project and bundle it with bawan rather than depend on an external eval service, retaining the maverick evals architecture (cases, judge, traces) behind an interface this project owns, so evaluation is a first-party capability.