---
id: bawan.macro.analytics.business-cycle
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build the business-cycle dashboard
sources:
  - path: bawan/macro/analytics.py
    startLine: 142
    endLine: 232
    digest: sha256:f0f7c19fab20a46ca10d828b294d8bf3fc5c3c43d70458b118de385c21081613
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

WHEN a caller requests the business-cycle dashboard, THE BUSINESS-CYCLE DASHBOARD SHALL report the NDC light signal (with 12-month history), composite score, and leading/coincident/lagging indices with month-over-month, year-over-year, and 6-month changes, and classify the phase from documented heuristic rules: contraction when the coincident index is more than 2% below its 120-month peak while leading year-over-year is at most 0, recovery when that drawdown exceeds 2% but leading year-over-year is positive, peak_risk when there is no drawdown but the leading 6-month change turns negative, and expansion otherwise. Missing indicators never abort the dashboard — they land in the errors list — and hot/cool score flags (>=32 / <=16) are emitted as heuristic signals, not advice.