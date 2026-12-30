---
id: bawan.derivatives.options.live-source.fetch-txo-settlements
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Fetch FinMind TXO settlement rows
sources:
  - path: bawan/derivatives/options/live_source.py
    startLine: 154
    endLine: 236
    digest: sha256:6511bafa5f0dfd6438efe3c990500ac5e14dec64a6d58307a4fe32e50b8f6fc9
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
---

WHEN fetching TXO settlements for a trade date, THE OPTIONS LIVE SOURCE SHALL query the FinMind dataset with a bearer token through the resilient HTTP client, keep only rows whose contract_date matches the requested token and carry a valid call/put type, a positive price (settlement preferred, close as fallback), and a positive strike, and return them as iv_surface rows; it raises ValueError for a malformed token and RuntimeError when the token is absent or the API does not return status 200.