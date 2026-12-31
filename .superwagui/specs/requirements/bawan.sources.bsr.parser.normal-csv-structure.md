---
id: bawan.sources.bsr.parser.normal-csv-structure
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: BSR Normal CSV Parsing
sources:
  - path: bawan/sources/bsr/parser.py
    startLine: 35
    endLine: 57
    digest: sha256:813065841c5637d7b27910f6cb40ebc1c11c229a1fead5c7b2186c6a3a017300
    certainty: static
  - path: bawan/sources/bsr/parser.py
    startLine: 91
    endLine: 114
    digest: sha256:d2858503e454b7a266172ea6523e77d0ca279d55f6a4c0a011523f6190a99ee7
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md（用戶核准；r1=05eea73）
---

WHEN parse_normal_csv receives a raw normal-trading CSV, THE PARSER SHALL strip the UTF-8 BOM, read the stock code from line 2, merge the left and right parallel column groups (序號,券商,價格,買進股數,賣出股數 ×2 with an empty separator column), split each branch field with regex ^([0-9A-Za-z]+)\s*(.*)$ into code and name (normalizing fullwidth spaces U+3000 in names to single halfwidth spaces and stripping), convert prices to Decimal (format like 2130.00) and share counts to int (defensively stripping thousands separators), and skip empty rows.