---
id: bawan.tech-debt.p0.msgpack-failure-log
type: requirement
ears: unwanted
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: msgpack 失敗改 log at debug
sources:
  - path: bawan/platform/serde.py
    startLine: 161
    endLine: 222
    digest: sha256:89e8d8f053b591621ec0e24a8564446719b7a277ab85a26de4714997fc7f2f16
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-9）
---

IF msgpack 序列化失敗，THEN platform serde 模組（bawan/platform/serde.py:208-211）shall log at debug level（保留 graceful fallback 到 json.dumps）——消除 `except Exception: pass` 静默吞失敗。