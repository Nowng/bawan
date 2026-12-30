---
id: bawan.tech-debt.p4.sqlite-uri-warning
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: SQLite URI SAWarning 消除
sources: []
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P4-2）
---

WHEN platform db 模組建立 SQLite 連線（bawan/platform/db.py:248,293），THE SYSTEM SHALL NOT 触发 SAWarning——`_warn_sqlite_uri_params` 守衛（db.py:171，warn-not-raise 是 2026-12-23 刻意設計、不可改 raise）不再 fired：找出 runtime URL 何處帶 mode/cache 等 URI-only 參數而無 `uri=true`（config/.env/預設值），補 `uri=true` 或清參數。