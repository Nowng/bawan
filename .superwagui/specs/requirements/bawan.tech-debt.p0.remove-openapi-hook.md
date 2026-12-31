---
id: bawan.tech-debt.p0.remove-openapi-hook
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: 移除 vestigial OPENAPI_PACKAGES hook
sources:
  - path: docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md
    startLine: 67
    endLine: 67
    digest: sha256:2d7056edbfdcf5de2d9db0ee64c7b790b9fb84422c7f00da6bb51df1f812b4b0
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-4）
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

platform registry 模組 shall not 包含 `OPENAPI_PACKAGES` export 與 `_is_openapi_package()` hook（bawan/platform/registry.py:216,282）——vestigial：空 tuple 令其恒 false，移除為零行為變更。