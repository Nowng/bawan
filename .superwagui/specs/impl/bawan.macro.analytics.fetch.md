---
id: bawan.macro.analytics.fetch
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Fetch an indicator with its observations
sources:
  - path: bawan/macro/analytics.py
    startLine: 26
    endLine: 40
    digest: sha256:37f831fc45e6c9e8fd16dcce44c17f65c0c89f928385ec7949a352a57c1f1a26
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
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

Returns one indicator looked up by source and code together with up to 100,000 of its observations (optionally filtered by dimension values); never raises for missing data — a missing indicator comes back with indicator None and an empty obs list.