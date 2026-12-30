---
id: bawan.macro.parsers.cbc.parse-cbc
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Parse Central Bank Cartesian payload into series
sources:
  - path: bawan/macro/parsers/cbc.py
    startLine: 50
    endLine: 101
    digest: sha256:150045055dd5776ab1e1272995c55f953c8b6629f68b034803afc20bd2ced18a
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

WHEN given a Central Bank of China JSON payload, THE CBC PARSER SHALL expand the Cartesian product of its structure-table labels into dimensioned observations — validating that every dataSets row has 1 + product-of-tables columns, capping tables at four dimensions, and raising ParseError on missing keys, malformed rows, or unparseable periods.