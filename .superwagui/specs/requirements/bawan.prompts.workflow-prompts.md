---
id: bawan.prompts.workflow-prompts
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.85
title: Workflow Prompts
sources:
  - path: bawan/platform/prompts.py
    startLine: 14
    endLine: 37
    digest: sha256:9683a2d7ec0c2b044f3443f818f64dcb43714d52064d3350ea16afaeedc40104
    certainty: static
  - path: bawan/platform/prompts.py
    startLine: 128
    endLine: 135
    digest: sha256:847cc22e47e585cf530005f7ed517e333fee4232fb360b23597dac0957ae06a1
    certainty: static
  - path: bawan/platform/prompts.py
    startLine: 40
    endLine: 61
    digest: sha256:2f847370df376101c9129dc03a186d373f2edb115d2b126d10bac40474c9f868
    certainty: static
  - path: bawan/platform/prompts.py
    startLine: 64
    endLine: 89
    digest: sha256:64e3bad63d56792a6fa0c5240c8e9ade79c454b62da56fa94310b1a1996de7de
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

WHEN an analyst requests the single-ticker analysis workflow, THE PROMPT GENERATOR SHALL return a markdown workflow covering data retrieval, indicator computation, support and resistance identification, and an outlook, optionally embedding the caller-supplied notes into the prompt text; WHEN the server is being assembled, THE PROMPT REGISTRY SHALL register the analysis and portfolio-review workflow prompts on the server and add the backtest workflow prompt only when the backtest-prompt flag is enabled; WHEN a portfolio review is requested, THE PROMPT GENERATOR SHALL return a markdown workflow covering per-holding analysis, allocation and risk checks, and rebalancing suggestions, optionally incorporating the caller-supplied notes into the prompt text; WHEN a backtest workflow is requested, THE PROMPT GENERATOR SHALL return a markdown workflow covering strategy selection, data range, run configuration, and performance review, optionally incorporating the caller-supplied strategy, symbol, and date-range hints into the prompt text.

Derives from maverick.server.prompts.analyze-stock, maverick.server.prompts.register, maverick.server.prompts.review-portfolio, maverick.server.prompts.run-backtest-workflow