---
id: bawan.market-data.river-chart-tool.impl-1
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: 河流圖實作：valuation_river＋valuation_history service
sources:
  - path: bawan/market_data/market/valuation_river.py
    startLine: 53
    endLine: 110
    digest: sha256:36d0e54c2a7fa79a504a3594a5c0f368da6847b0eb78c9558027c9daf900944a
    certainty: static
  - path: bawan/market_data/services/valuation_history.py
    startLine: 31
    endLine: 51
    digest: sha256:c1324ac0a263f0276f0c9d6b3a7327daedbd052a7df8861c03b1047b3afa88ed
    certainty: static
edges:
  - type: related_to
    to: bawan.market-data.river-chart-tool
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: P2 Task 1 impl-note。Spike 結論：BWIBBU_d 逐日歷史深度足以繪帶（5/25/50/75/95 百分位、每 5
      交易日抽樣 1 點）；上櫃 thị trường 依 spike 結果標註。
  - at: 2026-12-24
    by: agent
    action: note
    note: 筆誤更正：前一 note 中「上櫃 thị trường」應為「上櫃市場」；Spike 結論＝BWIBBU_d 逐日歷史深度足以繪帶，上櫃部分依
      spike 結果標註。
  - at: 2026-12-24
    by: agent
    action: edit
    note: digest 重算。Spike 結論更正：BWIBBU_d 逐日歷史深度足以繪帶；上櫃个股若無估值資料→data_notes
      標註（valuation_river.py:95）。
  - at: 2026-12-24
    by: human
    action: transition
    note: 使用者裁示 confirm all（P2 Task 1 impl-note）。
---

