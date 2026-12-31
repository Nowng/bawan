---
id: bawan.sources.yfinance.range-fetch
type: requirement
ears: event
status: generated
nature: technical
origin: inferred
confidence: 0.9
title: yfinance range 抓取模組回傳 bawan 原生型別
sources: []
edges:
  - type: related_to
    to: bawan.sources.yfinance.dependency-policy
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

WHEN 呼叫 fetch_range(symbol,start,end)，THE bawan/sources/yfinance 模組 SHALL 以 yf.Ticker(symbol).history(start,end+1日,interval="1d",auto_adjust=False) 抓取整段日線、回傳 bawan 原生型別（日線 bars＋調整因子＋事件）；yfinance SHALL 為 lazy import（僅函式內）；空結果或錯誤 SHALL 擲具名例外、不得 silently 回空。