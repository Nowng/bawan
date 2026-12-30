---
id: bawan.platform.tool-validation
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Re-word argument validation errors in Chinese
sources:
  - path: bawan/platform/validation.py
    startLine: 93
    endLine: 104
    digest: sha256:dacca8b2ed2b8ac50127b6481feb1e8ded4aa780834676fcd8a3a78c7d436ed8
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

IF a tool call fails argument validation and the underlying cause is a pydantic ValidationError, THEN THE VALIDATION MIDDLEWARE SHALL raise a ToolError joining every error's Chinese description with "；"; any other exception — including a ValidationError whose cause is not pydantic — propagates unchanged.

Derives from twsemcp.toolkit.validation.on-call-tool