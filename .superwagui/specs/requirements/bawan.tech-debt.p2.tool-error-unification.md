---
id: bawan.tech-debt.p2.tool-error-unification
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: MCP tool 錯誤統一為 ToolError
sources:
  - path: bawan/platform/decorators.py
    startLine: 23
    endLine: 51
    digest: sha256:fe04139bc61e31aedf9ea3fc3ee9816a66c55fe726cc3df8bbb9d946eac36620
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P2-1）
---

WHEN 任何 MCP tool 的失敗路徑触發，THE SYSTEM SHALL 經 `@handle_api_errors`（bawan/platform/decorators.py:23-51）抛 `ToolError`（client sees `isError=True`＋「查詢失敗: …」），消除 23 檔案的 `{"status": "error"}` dict 形状；例外保留：`price_history.py:67,81` batch 之 per-ticker error dict 保留為資料形状（刻意隔離設計，docstring 明言）、`briefing/service.py:236,241` per-section 隔離 dict 同理——top-level 失敗一律走 ToolError；`health_check.py:276-281` 為唯一無 `handle_api_errors` 的 `@mcp.tool`，迁移時補上。