---
id: bawan.platform.structured-output
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Return text plus structured content
sources:
  - path: bawan/platform/structured.py
    startLine: 31
    endLine: 38
    digest: sha256:13fc4a216a03149cf73030e6edbce1afb8ee5e409ea69f8440bb8f17143a6c13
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
---

WHEN a tool has a structured result, THE STRUCTURED-REPLY BUILDER SHALL return a ToolResult that keeps the human-readable text as its content and carries the result's JSON serialization as structuredContent.

Derives from twsemcp.toolkit.structured.structured-reply