---
id: bawan.tech-debt.p4.vectorbt-warning-policy
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: vectorbt Pandas4Warning 處理
sources: []
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P4-3）
---

測試套件 Pandas4Warning 總數（現 ~1960/1969，上游 vectorbt 1.2.2 × pandas 3.1.2 的 `inplace` 弃用）shall 清零或文件化：先查上游修復版（upgrade vectorbt）；無解則 pytest `filterwarnings` 文件化 suppression（理由：上游未修、非我方代码、pinned extra）；不改上游原始碼、不 monkey-patch。