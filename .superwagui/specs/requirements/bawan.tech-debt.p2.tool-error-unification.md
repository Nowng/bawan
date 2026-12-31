---
id: bawan.tech-debt.p2.tool-error-unification
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: MCP tool 錯誤統一為 ToolError
sources:
  - path: bawan/platform/decorators.py
    startLine: 50
    endLine: 86
    digest: sha256:eff86b14310a19e6e8e84448f622822a36e48efd41991de241c1324ec20a1fc8
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P2-1）
  - at: 2026-12-31
    by: agent
    action: edit
    note: review 修正（del_myafa46m_pejc Important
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

WHEN 任何 MCP tool 的失敗路徑触發，THE SYSTEM SHALL 經 `@handle_api_errors`（bawan/platform/decorators.py:23-51）抛 `ToolError`（client sees `isError=True`＋「查詢失敗: …」），消除 23 檔案的 `{"status": "error"}` dict 形状；例外保留：`price_history.py:67,81` batch 之 per-ticker error dict 保留為資料形状（刻意隔離設計，docstring 明言）、`briefing/service.py:236,241` per-section 隔離 dict 同理、`bawan/research/tools.py` 三工具之 typed `ResearchError` 回傳（service 設計上不抛研究層級失敗——`service.py` module docstring 明言；schema 由 `types.py` 釘死；e1eaf23 已宣告為刻意例外）保留為結構化 error payload——top-level 失敗一律走 ToolError（research typed channel 為唯一例外，其未預期例外仍走 ToolError）；`health_check.py:276-281` 為唯一無 `handle_api_errors` 的 `@mcp.tool`，迁移時補上。