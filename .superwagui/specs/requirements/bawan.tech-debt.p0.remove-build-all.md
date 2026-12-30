---
id: bawan.tech-debt.p0.remove-build-all
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: 移除死函數 build_all
sources: []
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-2）
---

evals tool_surface 的 seed 模組 shall not 包含 `build_all`（bawan/evals/tool_surface/seed.py:158）——只有 `seed.build` 被呼叫（bawan/evals/tool_surface/agent_server.py:48）；死函數 removal，零行為變更。