---
id: bawan.technical.pattern-tool.impl-1
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: K 線型態實作：detect＋工具壳
sources:
  - path: bawan/technical/patterns.py
    startLine: 307
    endLine: 336
    digest: sha256:371def4cd79e70a3bdb11c00809088dd3d7ed4c6e69b527e48d386180224dbe7
    certainty: static
  - path: bawan/technical/ta_tools.py
    startLine: 116
    endLine: 161
    digest: sha256:afbb01c298bc309ad80ea12b2840c3f477a6c3debfe83ea897f37dd28d45acad
    certainty: static
edges:
  - type: related_to
    to: bawan.technical.pattern-tool
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: P1 roadmap Task 2 impl-note（edges 回 requirement）
  - at: 2026-12-24
    by: sensei
    action: transition
    note: 使用者 review ok（m02133）：實作位置 citation verified。
---

