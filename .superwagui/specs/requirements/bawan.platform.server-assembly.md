---
id: bawan.platform.server-assembly
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Assemble all domain services onto one FastMCP server
sources:
  - path: bawan/platform/server.py
    startLine: 25
    endLine: 64
    digest: sha256:a3e9ad9b3af9c30bfe242fc6d66ca2e377f8d1d1c7c2a9f8d63e5728ad139e9c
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

WHEN the application boots, THE BAWAN MCP SERVER SHALL build a single FastMCP instance by resolving the shared platform settings, engine, and cache, then constructing MarketDataService first and injecting it into the screening, portfolio, and technical services, wiring JournalService into the portfolio tools, and configuring and registering every domain's tools and prompts; Backtesting and Research services are constructed and registered only when their optional extras are installed, so a base install never raises during assembly.

Derives from maverick.server.assembly.build-server