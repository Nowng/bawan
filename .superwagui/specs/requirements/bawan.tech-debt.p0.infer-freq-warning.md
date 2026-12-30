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
    startLine: 68
    endLine: 93
    digest: sha256:19771724f244b48cc223c07c0cdd36062cc866539b9ccac33a2cbe4bfcc7e97f
    certainty: static
  - path: bawan/platform/serde.py
    startLine: 114
    endLine: 134
    digest: sha256:15b0755c8a1c35bb372f4247df48c5c46b6381b3252aaec27fb0e0b7bda2c472
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-11）
---

WHEN platform serde 模組處理 pandas 頻率推斷（bawan/platform/serde.py:75,125），THE SYSTEM SHALL NOT 触发 `pd.infer_freq` Pandas4Warning——pandas 3.x 下修正用法；若無替代則局部 suppress＋文件化理由。