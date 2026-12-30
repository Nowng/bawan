---
id: bawan.tech-debt.p0.remove-utc-now
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: 移除死函數 utc_now
sources: []
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-3）
---

research synthesis 模組 shall not 包含 `utc_now`（bawan/research/agents/synthesis.py:396）——死函數 removal，零行為變更。