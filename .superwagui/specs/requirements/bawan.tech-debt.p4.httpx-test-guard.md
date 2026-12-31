---
id: bawan.tech-debt.p4.httpx-test-guard
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: 測試守衛補 httpx 覆蓋
sources:
  - path: tests/conftest.py
    startLine: 17
    endLine: 56
    digest: sha256:e4d9a958f9b6b0d06a156bdff16f299280ec359a83f520cb8954ab2b0299f571
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P4-4）
  - at: 2026-12-31
    by: Nowng
    action: transition
    note: T1–T16 實作完成、結果與設計一致；Nowng 裁示轉入審查隊列
  - at: 2026-12-31
    by: Nowng
    action: transition
    note: 全量驗證綠（pytest 3727 passed、lint-imports 13 KEPT、ruff clean、mypy 0
      errors、citations 808/808、drift 0）；Nowng 裁示 confirm 2026-12-31
---

測試網路守衛（tests/conftest.py:16-27，autouse 契約現只 patch `requests.Session.request`）shall 同時阻斷 `httpx.Client.send`/`AsyncClient.send`——保留 autouse 契約、只扩大覆蓋面；測試期間任何真实網路呼叫仍被阻斷。