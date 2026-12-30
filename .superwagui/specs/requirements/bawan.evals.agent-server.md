---
id: bawan.evals.agent-server
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Agent Server
sources:
  - path: bawan/evals/tool_surface/agent_server.py
    startLine: 37
    endLine: 62
    digest: sha256:2f88e31c51c245d5d188b530d853b909209693db6c2bc277e712d8ea0999af4a
    certainty: static
  - path: bawan/evals/tool_surface/agent_server.py
    startLine: 29
    endLine: 34
    digest: sha256:ab0315de35aff2b378b226cc5467d6feb6d9e696705dbce3163c38384cbc97a9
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

WHEN Claude Code starts the agent server for a subagent, THE AGENT SERVER SHALL read the current case from the pointer file, resolve $TMPDIR, clear every inherited environment variable, seed a fresh SQLite database for the case's data state in a scratch directory, chdir outside the repository, and replace itself with the Bawan stdio server via execve; WHEN the Bawan server is launched for an eval case, THE AGENT SERVER SHALL give it an environment containing only PATH, HOME, a DATABASE_URL pointing at the seeded case SQLite database, and CACHE_SQLITE_PATH pointing at the case's cache database.

Derives from maverick.evals.tool-surface.agent-server.main, maverick.evals.tool-surface.agent-server.server-env