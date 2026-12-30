---
id: bawan.screening.custom-catalog-tool.impl-1
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: 開放選股實作：custom_catalog＋custom_service＋工具壳
sources:
  - path: bawan/screening/custom_catalog.py
    startLine: 227
    endLine: 250
    digest: sha256:b2833c23250435454e021bb2d58e131e0e28b3db87c4294951864565a5af2b91
    certainty: static
  - path: bawan/screening/custom_service.py
    startLine: 167
    endLine: 318
    digest: sha256:0ea6371e2e5071c07f49a23a4e039a9b80c7524ef0b887c815449edf8e4e7c66
    certainty: static
edges:
  - type: related_to
    to: bawan.screening.custom-catalog-tool
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: P2 Task 5+6 impl-note：自訂欄位目錄（20 欄、6 運算子）於 custom_catalog.py；编排 service（技術
      13 欄重算、估値 3 欄快照、籌碼 4 欄 t86、universe 截斷）於 custom_service.py；工具壳
      screening_run_custom 於 tools.py。
  - at: 2026-12-24
    by: agent
    action: edit
    note: digest 重算。
  - at: 2026-12-24
    by: human
    action: transition
    note: 使用者裁示 confirm all（P2 Task 5+6 impl-note）。
---

