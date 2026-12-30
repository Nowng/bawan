---
id: bawan.tech-debt.p3.macro-db-session
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: macro tools db_session 重構
sources:
  - path: bawan/macro/tools.py
    startLine: 172
    endLine: 385
    digest: sha256:1238cc0d9c1fcff933189d5dbed926d29085c8aca6dba04232d7400f8865b09d
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P3-1）
---

WHEN 任何 macro MCP tool 執行，THE SYSTEM SHALL 經共享 `@contextmanager db_session()` helper 管理資料庫連線（bawan/macro/tools.py:30 `register_tools` 316 行、15× connect/close boilerplate 消除；15 個 tool closures 拆為逐 tool 函數）——tool 行為、輸出與錯誤形状與重構前一致（既有測試全程綠）。