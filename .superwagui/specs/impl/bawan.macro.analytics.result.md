---
id: bawan.macro.analytics.result
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Assemble a standard analytics result
sources:
  - path: bawan/macro/analytics.py
    startLine: 128
    endLine: 129
    digest: sha256:75923630effc417381cd38d8185874a2fb4643c2207e442f0966006c70ef7bbe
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

Assembles the standard analytics envelope: as_of, signals, and errors plus any caller-supplied keyword fields.