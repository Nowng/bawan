---
id: bawan.technical.price-tools
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Price Tools
sources:
  - path: bawan/technical/price_tools.py
    startLine: 152
    endLine: 206
    digest: sha256:920f4ce4e5cee9978e6bd73c72f8e883953bc3a3e44a70b7a71787398e5f9a88
    certainty: static
  - path: bawan/technical/price_tools.py
    startLine: 147
    endLine: 287
    digest: sha256:f2ba24cf157c8580f014fe81f685b60f844200cf2d85213d518f8c2b11a8c22f
    certainty: static
  - path: bawan/technical/price_tools.py
    startLine: 115
    endLine: 116
    digest: sha256:619919c5edab4f8a3bc6d369c3f606720183430f0af68b23a12924ea7618353e
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
  - at: 2026-12-31
    by: agent
    action: edit
    note: 重錨定：src[0]/src[1] T12 重構改寫（函式全段）、src[2] 行號平移（digest 不變），EARS 本文不變
---

WHEN asked for a stock's 還原權息 daily K-line, THE TOOL SHALL return the ex-rights/ex-dividend events and adjustment factors from the span's first day through today, plus adjusted OHLC bars with raw closes and volume, as both text and structured content — and IF the range has no listed trading data, THEN raise a ToolError saying so; WHEN asked for a stock's technical indicators, THE TOOL SHALL compute MA5/10/20/60, KD(9,3,3), RSI(14), MACD(12,26,9), Bollinger(20,2), and volume moving averages from about seven months of daily bars — using 還原權息 prices by default — and return the latest day's values with relative-position wording plus the most recent days (clamped to 1–60) as text and structured content; IF fewer than 30 valid trading days exist, THEN raise a ToolError; WHEN given start and end months as YYYYMM (end defaulting to start), THE MONTH-SPAN PARSER SHALL return the end month and the inclusive month count, defaulting to the last 3 months when start is empty; IF a month is malformed or impossible, the start is later than the end, or the span exceeds 12 months, THEN return the Chinese error message with 0 instead.

Derives from twsemcp.tools.analytics.price-tools.get-adjusted-price-history, twsemcp.tools.analytics.price-tools.get-technical-indicators, twsemcp.tools.analytics.price-tools.parse-months