---
id: bawan.taalgo.options-iv-greeks
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: TA/algo — Phase 3c：选择权 IV/Greeks（Black-76 纯 numpy pricer＋IV 曲面＋官方 delta 交叉验证）
sources:
  - path: docs/design/2026-12-18-bawan-ta-algo-roadmap-plan.md
    startLine: 1
    endLine: 106
    digest: sha256:86d561d6bc8cf22bd673aef5422a92ed6162db604de0bfb9e655dff58f74caf5
    certainty: static
  - path: bawan/derivatives/taifex/options_analytics.py
    startLine: 14
    endLine: 110
    digest: sha256:428f9ca618313aaf80b164dabf4924aa3cf44dd876874c27a8f84851fb9d4672
    certainty: static
  - path: docs/design/p2e-options-dataprobe.md
    startLine: 1
    endLine: 59
    digest: sha256:6c499f54218cf0ed0b8f56bd020c500731ff5190b684505bc49221f718cb58ee
    certainty: static
edges: []
review:
  - at: 2026-12-18
    by: agent
    action: create
    note: Roadmap Phase 3c；裁示 m15401#6 降級预案。
  - at: 2026-12-18
    by: agent
    action: transition
    note: 六裁決已拍板（m15401），送審。
  - at: 2026-12-18
    by: user
    action: transition
    note: 使用者裁示確認（m15494）。
  - at: 2026-12-18
    by: agent
    action: edit
    note: 前置探测完成（2026-12-18 实测）：FinMind 免费层日频可行→完整 IV 曲面交付、降级预案不触发；报告入引用。
  - at: 2026-12-18
    by: agent
    action: note
    note: live-fetch wrapper 已實作（follow-up，用戶指示 m20402）：新增工具
      options_iv_surface_live（bawan/derivatives/options/live_source.py:build_live_surface＋tools.py）。標的價
      F 解析順序：显式 futures_price→TAIFEX 結算價→put-call parity 中位數；報價列以 FinMind
      TaiwanOptionDaily(dataset=TXO) 為主來源（需 FINMIND_API_TOKEN）。工具數
      253→254、derivatives 20→21；gates 全綠（全量 suite 3319 passed、lint-imports 11
      kept、verify 276/276）。
  - at: 2026-12-18
    by: agent
    action: create
    note: Roadmap Phase 3c；裁示 m15401#6 降級预案。
  - at: 2026-12-18
    by: agent
    action: transition
    note: 六裁決已拍板（m15401），送審。
  - at: 2026-12-18
    by: user
    action: transition
    note: 使用者裁示確認（m15494）。
  - at: 2026-12-18
    by: agent
    action: edit
    note: 前置探测完成（2026-12-18 实测）：FinMind 免费层日频可行→完整 IV 曲面交付、降级预案不触发；报告入引用。
  - at: 2026-12-18
    by: agent
    action: note
    note: live-fetch wrapper 已實作（follow-up，用戶指示 m20402）：新增工具
      options_iv_surface_live（bawan/derivatives/options/live_source.py:build_live_surface＋tools.py）。標的價
      F 解析順序：显式 futures_price→TAIFEX 結算價→put-call parity 中位數；報價列以 FinMind
      TaiwanOptionDaily(dataset=TXO) 為主來源（需 FINMIND_API_TOKEN）。工具數
      253→254、derivatives 20→21；gates 全綠（全量 suite 3319 passed、lint-imports 11
      kept、verify 276/276）。
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

