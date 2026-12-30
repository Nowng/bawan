---
id: bawan.derivatives.options.live-source.resolve-finmind-token
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Resolve the FinMind API token from the environment
sources:
  - path: bawan/platform/finmind_token.py
    startLine: 21
    endLine: 28
    digest: sha256:12036b9d829ab30813a959329e23b71a3fd488fad2fb91438e4219bc2c9222aa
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
  - at: 2026-12-30
    by: agent
    action: edit
    note: T3 (tech-debt 0.6) moved the resolver to bawan/platform/finmind_token.py
      (resolve_finmind_token, SecretStr|None shared by research config and options
      live source); re-anchored source and body.
---

Reads the FINMIND_API_TOKEN environment variable and returns its stripped value wrapped in SecretStr, or None when unset or blank. Shared resolver (tech-debt 0.6) for research settings and the options live source.