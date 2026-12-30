---
id: bawan.macro.normalize.clean-dim
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Normalize dimension labels
sources:
  - path: bawan/macro/normalize.py
    startLine: 110
    endLine: 114
    digest: sha256:810be7db56a1e420b148809592ca8d8b9699229b5d0349bc09371b3a2ed8777f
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

Returns the stripped dimension label, or None when the input is a missing marker (stored downstream as empty string).