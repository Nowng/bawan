---
id: bawan.macro.parsers.ndc.parse-csv
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.8
title: Parse one NDC data CSV into series
sources:
  - path: bawan/macro/parsers/ndc.py
    startLine: 27
    endLine: 55
    digest: sha256:5f412ddda919e05be6e7b2b14dd0e027bfa0a6be5593af4bb4c13a7f172879d2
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

WHEN parsing one NDC data CSV, THE NDC PARSER SHALL require a Date first column, turn each remaining column into a monthly series coded with the file-stem prefix, and raise ParseError on a too-short file, an unexpected header, or a row without a parseable date.