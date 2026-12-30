---
id: bawan.tech-debt.p4.mypy-enablement
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: 啟用 mypy（platform/＋macro/）
sources:
  - path: pyproject.toml
    startLine: 34
    endLine: 34
    digest: sha256:fae5985d6759aea3cef4988de26ad6bd6ff56cadb9bb01605c59eecb68953b3c
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P4-1）
---

repository SHALL 啟用 mypy（pyproject.toml 加依賴＋配置；dev extras 現只有 pytest/import-linter/ruff）——首批 strict-ish scope 涵蓋 `bawan/platform/` 與 `bawan/macro/`，修到 green 後再評估扩大；不引入 runtime 行為變更。