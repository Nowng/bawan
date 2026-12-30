---
id: bawan.tech-debt.p5.monthly-fetch-robustness
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: 月級 fetch 失敗處理（retry/backoff＋diagnose-first）
sources:
  - path: bawan/sources/twse/stock_day.py
    startLine: 61
    endLine: 62
    digest: sha256:31044b20c9d05113edbe35699ea6a78d693e7ccea473a4cbe4bee394817bab38
    certainty: static
  - path: bawan/market_data/services/price_history.py
    startLine: 180
    endLine: 180
    digest: sha256:ec1a995b1b919d42f1916221bffe8761ef417e0e2dba9a4983e85b8c499a36b9
    certainty: static
  - path: bawan/market_data/services/price_history.py
    startLine: 135
    endLine: 148
    digest: sha256:72eb9f54ad7fa5eb4a8e72367e2dfdc15fe47b1c80af129165c9abb09e03c3d1
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P5-1）
---

WHEN 長 range 價格歷史請求（market_data_get_price_history，bawan/market_data/services/price_history.py:180）跨越多個曆月，THE SYSTEM SHALL 每曆月一請求（既有：price_adapter.py:88-92＋price_series.py:61-67）並對失敗月 retry/backoff（尊重既有 breaker 狀態，api_client.py:51,164-174，不另建 rate-limit 機制）；被節流月與無資料月 shall 區分（stock_day.py:61-62 stat!=OK/空→None 之静默空月不可與合法無資料月混同）；`_validate_history` 的 fail-loud＋cache-preserve 契約保留（price_history.py:135,148）。diagnose-first：紅測試以 probe（mock stat!=OK/空月/breaker open＋live TWSE 若可行）確認的失敗模式寫，不照「節流中斷一次 fetch」原假設（該假設已证伪：月度 chunk 與 cooldown 皆已存在）。