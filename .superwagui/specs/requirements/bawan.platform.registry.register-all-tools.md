---
id: bawan.platform.registry.register-all-tools
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register all tool domains fail-fast
sources:
  - path: bawan/platform/registry.py
    startLine: 238
    endLine: 267
    digest: sha256:7d48480fdd980f15a71d491798745c63eaf197d65f342ac6312b395540eaa23f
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
  - at: 2026-12-30
    by: agent
    action: edit
    note: "2026-12-30: tech-debt T1/T2 removed OPENAPI_PACKAGES/_is_openapi_module above register_all_tools (shift to lines 238-267); re-anchored citation range 227-246 -> 238-267, digest -> 7d48480f. EARS body unchanged."
---

WHEN server assembly calls it, THE TOOL REGISTRY SHALL discover every tool-domain module, import it, and register its tools through a ToolRegistrar carrying the module's source tags, returning the RegisteredTools record; IF a module cannot be imported, lacks register_tools, or raises while registering, THEN it SHALL fail fast so the server never starts with silently missing tools.