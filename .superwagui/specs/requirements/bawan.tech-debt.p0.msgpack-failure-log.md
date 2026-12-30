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
    startLine: 208
    endLine: 211
    digest: sha256:b885f9c6508a5e54bf6a1687c44c605c2dcb69cf5439143b0858806fd41a6b65
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-9）
---

IF msgpack 序列化失敗，THEN platform serde 模組（bawan/platform/serde.py:208-211）shall log at debug level（保留 graceful fallback 到 json.dumps）——消除 `except Exception: pass` 静默吞失敗。