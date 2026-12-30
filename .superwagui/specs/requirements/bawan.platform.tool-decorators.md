---
id: bawan.platform.tool-decorators
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Report tool failures as localized MCP ToolError
sources:
  - path: bawan/platform/decorators.py
    startLine: 50
    endLine: 86
    digest: sha256:0fb69ac69dd7dcc54bef8edc5b434773b7b38db330a6e304a066806f0f0035ee
    certainty: static
  - path: bawan/platform/decorators.py
    startLine: 26
    endLine: 47
    digest: sha256:1c4f6d91599a8809ce2a30d741321ffaf84a534dabf4e524975f3f57f4b51344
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
---

WHEN applied to a tool function, THE BAWAN TOOL-ERROR DECORATOR SHALL keep the tool a plain sync function that FastMCP runs in a worker thread and make it report failures as an MCP ToolError carrying the localized query-failed message instead of a success-looking string or FastMCP's generic English text; IF the tool raises, THEN the decorator SHALL let a ToolError pass through unchanged, convert an InvalidArgument into a ToolError with its own message, and for any other exception log it (including the code argument when use_code_param is set) and raise a ToolError with the localized query-failed message.

Derives from twsemcp.toolkit.decorators.handle-api-errors, twsemcp.toolkit.decorators.wrapper