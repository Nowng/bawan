---
id: bawan.sources.bsr.parser.format-guard
type: requirement
ears: unwanted
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: BSR CSV Format Guard
sources: []
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md（用戶核准；r1=05eea73）
---

IF the stock code read from the CSV does not match the expected stock id, or IF a second stock section appears (v1 supports single-stock single-section reports only), THEN THE PARSER SHALL raise UpstreamFormatError rather than returning partial or misattributed rows. Error handling across the package SHALL reuse the existing hierarchy in bawan/platform/errors.py (InvalidArgument, UpstreamFormatError, UpstreamUnavailable) and SHALL NOT introduce new exception classes.