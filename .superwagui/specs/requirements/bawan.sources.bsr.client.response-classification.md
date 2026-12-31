---
id: bawan.sources.bsr.client.response-classification
type: requirement
ears: state
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: BSR Response Classification
sources:
  - path: bawan/sources/bsr/client.py
    startLine: 109
    endLine: 170
    digest: sha256:c07ee9c86cfba6603cd735372b1f0c9012fdb9bd377ef61093329acff6ca2429
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md（用戶核准；r1=05eea73）
---

WHILE processing the POST response page, THE BSR CLIENT SHALL classify the outcome into exactly one of four branches: (1) a HyperLink_DownloadCSV href is present → success path (download and parse the CSV); (2) the Label_ErrorMsg element contains 查無資料 → NO_DATA, non-retryable (an identical resubmission yields the identical result); (3) Label_ErrorMsg contains captcha-related text, or the page has neither a download link nor any error text (stale-session silent-fail mode, empirically 13314B with no link and no error string) → retryable with a fresh session; (4) a requests.RequestException network transient → retryable.