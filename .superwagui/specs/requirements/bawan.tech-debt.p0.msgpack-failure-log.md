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
    startLine: 158
    endLine: 213
    digest: sha256:d51c92e18db1be298c7af3f5f2d3fd528e417c30d9d52d23e01c254a646ea56e
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-9）
---

IF msgpack 序列化失敗，THEN platform serde 模組（bawan/platform/serde.py:208-211）shall log at debug level（保留 graceful fallback 到 json.dumps）——消除 `except Exception: pass` 静默吞失敗。