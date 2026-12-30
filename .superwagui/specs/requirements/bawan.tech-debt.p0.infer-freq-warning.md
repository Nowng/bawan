---
id: bawan.tech-debt.p0.infer-freq-warning
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: 修正 pd.infer_freq Pandas4Warning
sources:
  - path: bawan/platform/serde.py
    startLine: 75
    endLine: 75
    digest: sha256:344fbc52c19ddd36e98b3fa534464d4955e9b7ad5d6f4d28b2a60286ec9bb805
    certainty: static
  - path: bawan/platform/serde.py
    startLine: 125
    endLine: 125
    digest: sha256:344fbc52c19ddd36e98b3fa534464d4955e9b7ad5d6f4d28b2a60286ec9bb805
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-11）
---

WHEN platform serde 模組處理 pandas 頻率推斷（bawan/platform/serde.py:75,125），THE SYSTEM SHALL NOT 触发 `pd.infer_freq` Pandas4Warning——pandas 3.x 下修正用法；若無替代則局部 suppress＋文件化理由。