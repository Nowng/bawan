---
id: bawan.tech-debt.p0.trim-harness-all
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: 裁剪 evals harness __all__
sources:
  - path: docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md
    startLine: 68
    endLine: 68
    digest: sha256:061e2d9dadcaca2a8cc21ef72fb63c46e5f256b5988133bf54869ba6f73c861d
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-5）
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

evals harness 模組的 `__all__`（bawan/evals/harness.py:386）shall 裁剪至實際被消費的名稱——AgentRunner/EvalRun/JudgeFn/SeedResult 零外部引用、自 export 移除；public API 行為不變。