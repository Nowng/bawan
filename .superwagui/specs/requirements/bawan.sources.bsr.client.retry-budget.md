---
id: bawan.sources.bsr.client.retry-budget
type: requirement
ears: unwanted
status: generated
nature: technical
origin: explicit
confidence: 0.85
title: BSR Retry Budget and Exhaustion
sources:
  - path: bawan/sources/bsr/client.py
    startLine: 109
    endLine: 169
    digest: sha256:43496b5164043d23fb997bb810058f477b2f5e3761bf0e4a27735ff7409b6c8e
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md（用戶核准；r1=05eea73）
---

IF a retryable failure occurs (OCR miss — fewer than 5 alphanumeric characters or non-alphanumeric output; captcha-related error text; silent-fail response; network transient), THEN THE BSR CLIENT SHALL retry with a brand-new session, at most 6 attempts total, with increasing intervals of at least 1 second between attempts. IF all attempts are exhausted, THEN THE BSR CLIENT SHALL raise UpstreamUnavailable whose message includes the attempt count and the last failure reason. A NO_DATA outcome (branch 2 of response classification) SHALL NOT consume retry budget and SHALL NOT be retried.