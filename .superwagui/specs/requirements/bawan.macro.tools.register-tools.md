---
id: bawan.macro.tools.register-tools
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register the 15 macro-cache tools on the server
sources:
  - path: bawan/macro/tools.py
    startLine: 181
    endLine: 394
    digest: sha256:1238cc0d9c1fcff933189d5dbed926d29085c8aca6dba04232d7400f8865b09d
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN the macro domain is registered on the FastMCP server, THE MACRO TOOL REGISTRATION SHALL register the 15 macro-cache tools with API-error handling and a SQLite cache path resolved at registration time (BAWAN_MACRO_DB environment variable, else macro.db under the bawan-mcp root); the optional client argument stays unused because every tool reads the local cache, never a live API.