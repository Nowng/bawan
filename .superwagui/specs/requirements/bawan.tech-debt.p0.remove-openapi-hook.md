---
id: bawan.tech-debt.p0.remove-openapi-hook
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: 移除 vestigial OPENAPI_PACKAGES hook
sources: []
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-4）
---

platform registry 模組 shall not 包含 `OPENAPI_PACKAGES` export 與 `_is_openapi_package()` hook（bawan/platform/registry.py:216,282）——vestigial：空 tuple 令其恒 false，移除為零行為變更。