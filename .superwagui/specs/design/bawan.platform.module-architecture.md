---
id: bawan.platform.module-architecture
type: design-decision
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Namespace spec ids by target-architecture domain
sources:
  - path: docs/design/2026-12-12-bawan-spec-design.md
    startLine: 104
    endLine: 130
    digest: sha256:09c7b7c2be27894d7dce13df967d24ce072157343cffb99264ac566731a10ecd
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

THE BAUAN SPEC SHALL give every node an id of the form bawan.<domain>.<feature>[.<aspect>], where <domain> is one of the target-architecture prefixes (platform, marketdata, derivatives, chips, technical, screening, backtest, portfolio, research, prompts, evals) rather than a legacy code path, so the module tree mirrors bawan's intended architecture.