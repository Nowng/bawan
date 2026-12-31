---
id: bawan.sources.ticker-map.public-api
type: requirement
ears: optional
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: 外部更新 API＋CLI（不暴露 MCP tool）
sources:
  - path: bawan/sources/ticker_map/__init__.py
    startLine: 23
    endLine: 45
    digest: sha256:cde16310ebdc547907427dd2bed3ae08cebf53479caeb4f65b80865659255901
    certainty: static
  - path: bawan/sources/ticker_map/__main__.py
    startLine: 25
    endLine: 58
    digest: sha256:6de1dd958f262516cf77b304562fb14d063863c42d79593c534bde6183a87258
    certainty: static
edges:
  - type: related_to
    to: bawan.sources.ticker-map.freshness-guard
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

WHERE 外部模組需要更新對照表，THE ticker_map 套件 __init__ SHALL 暴露 sync_ticker_map(force: bool = False) -> SyncResult；WHERE 以命令列維護，THE CLI SHALL 提供 python -m bawan.sources.ticker_map {sync|status|search|insert|delete|replace}（sync 含 --force；無 seed 子命令——初始建表由 sync 完成）；對照表維護 SHALL NOT 暴露為 MCP tool（是否暴露列後續）。