---
id: bawan.research.tools
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Research Tools
sources:
  - path: bawan/research/tools.py
    startLine: 159
    endLine: 170
    digest: sha256:db037d7a9cdcc3d2b701079fd8431bcdf39bd8d64919fc61c9bc12fd5799d8f8
    certainty: static
  - path: bawan/research/tools.py
    startLine: 107
    endLine: 127
    digest: sha256:590f3c83fc0176c1f1306649f0aabc99c14a2905aefd250ce8f4b314d708c0e0
    certainty: static
  - path: bawan/research/tools.py
    startLine: 131
    endLine: 149
    digest: sha256:a95bbe140fd155c5bf89158377084ca2c38387fb42783a5f811386a17b9e439c
    certainty: static
  - path: bawan/research/tools.py
    startLine: 77
    endLine: 103
    digest: sha256:a9d5b0e4dd76fbf46f0b8eca44445ebb9984af0de9f231555f5869da8fd8bd6b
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

WHEN register is called, THE RESEARCH TOOLS MODULE SHALL register all three research_* tools with readOnlyHint and openWorldHint annotations, or — when the [research] extra (langgraph/exa-py) is not installed — register zero tools and log one warning telling the user to install the extra; it never raises either way, so a base install boots without a traceback; WHEN the research_analyze_company tool is invoked with a symbol and optional include_competitive_analysis and persona, THE RESEARCH TOOLS SHALL delegate to ResearchService.analyze_company and return the typed result envelope as JSON with status "success"; any failure returns {"status": "error", "error": ...}; WHEN the research_analyze_sentiment tool is invoked with a topic and optional timeframe and persona, THE RESEARCH TOOLS SHALL delegate to ResearchService.analyze_sentiment and return the typed result envelope as JSON with status "success"; any failure returns {"status": "error", "error": ...}; WHEN the research_run_comprehensive tool is invoked with a query and optional persona, research_scope, max_sources, and timeframe, THE RESEARCH TOOLS SHALL delegate to ResearchService.run_comprehensive and return the typed result envelope as JSON with status "success"; any failure — missing service or a raised exception — returns {"status": "error", "error": ...}.

Derives from maverick.research.tools.register, maverick.research.tools.research-analyze-company, maverick.research.tools.research-analyze-sentiment, maverick.research.tools.research-run-comprehensive