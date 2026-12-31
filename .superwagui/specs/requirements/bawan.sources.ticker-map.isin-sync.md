---
id: bawan.sources.ticker-map.isin-sync
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: ISIN 官方對照表同步：三 mode 平行＋cp950 regex 解析
sources:
  - path: bawan/sources/ticker_map/sync.py
    startLine: 97
    endLine: 125
    digest: sha256:9448764b6e35b07fb017f92326bfe12b6c480c0183c22c5f0f2dda5a1d2a89f0
    certainty: static
  - path: bawan/sources/ticker_map/sync.py
    startLine: 128
    endLine: 183
    digest: sha256:44d68d5087d168a2c0c42f07023b00ee58d74598d583b4dc88f72c566e3827eb
    certainty: static
  - path: bawan/sources/ticker_map/sync.py
    startLine: 230
    endLine: 243
    digest: sha256:4e496a47131ef6f7fb9b2c2b30478316878fc5d39a35846ec910d64a17c76084
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

WHEN 執行同步，THE ticker_map SHALL 抓取證交所 ISIN 官方對照表 strMode=2（上市：股票／ETF／創新板）、4（上櫃：股票／ETF）、5（興櫃：全部），三 mode 平行；排除權證（上市股票／ETF 權證區段）與 ETN 等特別商品；strMode=3/6/7/11（債券／期貨選擇權／基金／指數）不在同步範圍；解析 SHALL 以 cp950 解碼＋regex（單一 <td> 列＝分節標題、7 欄列＝資料、第一格以全角空格 \u3000 切割出 4 位數字代號＋名稱）；解析失败（TWSE 改版）SHALL 擲具名例外、保留舊表＋log、SHALL NOT 寫入部分結果。