---
id: bawan.factor.service.factor-service
type: requirement
ears: ubiquitous
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Factor analysis service over records and prices
sources:
  - path: bawan/factor/service.py
    startLine: 33
    endLine: 151
    digest: sha256:962de395f7a6983ada0ce5c53ae920a3bfa9da357e4caf24cccd537307ca5332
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

THE FACTOR SERVICE SHALL turn factor records into a validated date × ticker panel, join it with market Close prices, and compute information-coefficient, quantile-return, or rank-autocorrelation turnover statistics over the joined data.