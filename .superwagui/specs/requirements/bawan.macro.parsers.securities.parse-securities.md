---
id: bawan.macro.parsers.securities.parse-securities
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Parse securities CSV into monthly series
sources:
  - path: bawan/macro/parsers/securities.py
    startLine: 109
    endLine: 170
    digest: sha256:79ff8a0e63f42dfc412f75dfed5fdf3fd45e63c7353271152cc00c4707617315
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

WHEN the securities clearing-deposits CSV payload is parsed, THE SECURITIES PARSER SHALL normalize line endings and strip the BOM, require a header whose first column is 年月, parse every row merge-first, then re-parse with median-constrained minimum-cost splitting until the per-column medians stabilize (at most three rounds), and return one monthly Series per data column. IF the input is empty, the header is unexpected, a date is unparseable, or a row cannot be recomposed, THEN THE SECURITIES PARSER SHALL raise ParseError.