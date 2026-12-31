---
id: bawan.tech-debt.p5.monthly-fetch-robustness
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: 月級 fetch 失敗處理（retry/backoff＋diagnose-first）
sources:
  - path: bawan/sources/twse/stock_day.py
    startLine: 64
    endLine: 90
    digest: sha256:31eb013fa3606626a3e50b8a0341a2896e00a4773cc346b06ae3a0a0a44e3cc3
    certainty: static
  - path: bawan/market_data/services/price_history.py
    startLine: 61
    endLine: 227
    digest: sha256:0ec14dbdcae668662894e9d55833d2b0980f1210aed16557dcd5bf4a98ea100e
    certainty: static
  - path: bawan/market_data/services/price_history.py
    startLine: 61
    endLine: 227
    digest: sha256:0ec14dbdcae668662894e9d55833d2b0980f1210aed16557dcd5bf4a98ea100e
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P5-1）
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

WHEN 長 range 價格歷史請求（market_data_get_price_history，bawan/market_data/services/price_history.py:180）跨越多個曆月，THE SYSTEM SHALL 每曆月一請求（既有：price_adapter.py:88-92＋price_series.py:61-67）並對失敗月 retry/backoff（尊重既有 breaker 狀態，api_client.py:51,164-174，不另建 rate-limit 機制）；被節流月與無資料月 shall 區分（stock_day.py:61-62 stat!=OK/空→None 之静默空月不可與合法無資料月混同）；`_validate_history` 的 fail-loud＋cache-preserve 契約保留（price_history.py:135,148）。diagnose-first：紅測試以 probe（mock stat!=OK/空月/breaker open＋live TWSE 若可行）確認的失敗模式寫，不照「節流中斷一次 fetch」原假設（該假設已证伪：月度 chunk 與 cooldown 皆已存在）。