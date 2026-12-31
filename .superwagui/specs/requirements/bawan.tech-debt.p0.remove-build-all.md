---
id: bawan.tech-debt.p0.remove-build-all
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: 移除死函數 build_all
sources:
  - path: docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md
    startLine: 65
    endLine: 65
    digest: sha256:898b219c78e095f8e9463c5073294f319cbb6485f7b18a1eded490943bbf77c0
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-2）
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

evals tool_surface 的 seed 模組 shall not 包含 `build_all`（bawan/evals/tool_surface/seed.py:158）——只有 `seed.build` 被呼叫（bawan/evals/tool_surface/agent_server.py:48）；死函數 removal，零行為變更。