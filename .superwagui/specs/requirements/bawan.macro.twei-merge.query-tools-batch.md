---
id: bawan.macro.twei-merge.query-tools-batch
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: twei merge — 7 query tools
  (sync/sync_status/search/describe/get_series/compare/latest)
sources:
  - path: bawan/macro/tools.py
    startLine: 172
    endLine: 385
    digest: sha256:1238cc0d9c1fcff933189d5dbed926d29085c8aca6dba04232d7400f8865b09d
    certainty: static
  - path: bawan/macro/queries.py
    startLine: 16
    endLine: 20
    digest: sha256:e195ac543e7362c0917f631172e155411f2730a93b7d672ffb35dd7d82b63a88
    certainty: static
edges: []
review:
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 1): 7 query tools ported to bawan/macro/
      per user rulings m14535 (naming B+twei_ infix, placement bawan/macro/).
      Plan bawan/2026-12-17-bawan-twei-merge-plan.md."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: "User confirmed at spec gate (m14700): 「確認。開始往下進行」. Proceeding to plan
      Task 2 (core port)."
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Rename ruling m15163: tool names in spec body updated to macro_ prefix."
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 1): 7 query tools ported to bawan/macro/
      per user rulings m14535 (naming B+twei_ infix, placement bawan/macro/).
      Plan bawan/2026-12-17-bawan-twei-merge-plan.md."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: "User confirmed at spec gate (m14700): 「確認。開始往下進行」. Proceeding to plan
      Task 2 (core port)."
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Rename ruling m15163: tool names in spec body updated to macro_ prefix."
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN 客戶端呼叫 bawan macro 網域查詢工具（bawan_twei_sync、bawan_twei_sync_status、bawan_search_indicators、bawan_describe_indicator、bawan_twei_get_series、bawan_twei_compare、bawan_twei_latest）THEN 系統 SHALL 透過本地 SQLite 快取提供：指標目錄搜尋（FTS5＋CJK LIKE 備援）、維度指定序列擷取、多序列日期對齊（pandas）、最新一期速查；同步採 per-source 隔離，單一來源失敗不影響其他來源。