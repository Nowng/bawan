---
id: bawan.tech-debt.p0.infer-freq-warning
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: 修正 pd.infer_freq Pandas4Warning
sources:
  - path: bawan/platform/serde.py
    startLine: 68
    endLine: 97
    digest: sha256:a79b7689eef06bae5cf4fb0498de1d0d38f1584d5a6066f017f093e8d4332af7
    certainty: static
  - path: bawan/platform/serde.py
    startLine: 118
    endLine: 142
    digest: sha256:7817214b65b8d96c0b574d7251ff79dc855d33b6d16561adce0294393dd15534
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-11）
  - at: 2026-12-30
    by: agent
    action: edit
    note: 已實作（T7）：call-site 局部 opt-in
      pd.option_context("future.infer_freq_returns_offset", True)——回傳
      BaseOffset、DatetimeIndex.freq 兩式皆收、pandas 4 前向兼容；未採全局 set_option 或
      suppress。測試 tests/unit/test_serde.py::test_infer_freq_*。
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

WHEN platform serde 模組處理 pandas 頻率推斷（bawan/platform/serde.py:75,125），THE SYSTEM SHALL NOT 触发 `pd.infer_freq` Pandas4Warning——pandas 3.x 下修正用法；若無替代則局部 suppress＋文件化理由。