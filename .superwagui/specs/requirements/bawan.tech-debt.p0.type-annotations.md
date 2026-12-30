---
id: bawan.tech-debt.p0.type-annotations
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: 補齊型別註解缺口
sources: []
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-10）
---

research domain 的 `register_tools`（bawan/research/__init__.py:155，唯一無註解的 domain register_tools）、macro/sync.py:110,135,213,240 的 conn 參數、platform/validation.py:91 的 `on_call_tool` shall 具備型別註解，與其余 domain 签名一致——零行為變更。