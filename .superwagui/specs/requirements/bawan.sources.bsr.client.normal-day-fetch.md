---
id: bawan.sources.bsr.client.normal-day-fetch
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: BSR Normal-Day Fetch Flow
sources:
  - path: bawan/sources/bsr/client.py
    startLine: 82
    endLine: 102
    digest: sha256:ea40daf75d145b0b36edfc73d4c4e1fc78eb0c60a0b08c1afe4eb4ef62a268a2
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md（用戶核准；r1=05eea73）
---

WHEN a stock query is issued for a 4-digit listed stock id, THE BSR CLIENT SHALL fetch the latest business day's normal-trading branch CSV from bsr.twse.com.tw/bshtm/bsMenu.aspx using a brand-new requests.Session per attempt with a 15s per-request timeout: GET the menu page and parse all hidden inputs (__VIEWSTATE, __VIEWSTATEGENERATOR, __EVENTVALIDATION) plus the CaptchaImage.aspx?guid=<uuid> captcha guid, GET the captcha image bytes, classify it with ddddocr (lazy import; process-level cached OCR instance) requiring exactly 5 alphanumeric characters, POST the form (hidden fields + TextBox_Stkno + CaptchaControl1 + RadioButton_Normal + btnOK=查詢), locate the HyperLink_DownloadCSV href on the response page, and download the CSV decoded as utf-8-sig.