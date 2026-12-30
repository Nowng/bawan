---
id: bawan.derivatives.payoff-tool.impl-1
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: payoffs 實作：compute_payoffs＋工具壳
sources:
  - path: bawan/derivatives/options/payoff.py
    startLine: 93
    endLine: 155
    digest: sha256:028db43a89edaa73ce7139626518cb6ecef84e985b5289d920f4649350c0e4cd
    certainty: static
  - path: bawan/derivatives/options/tools.py
    startLine: 182
    endLine: 203
    digest: sha256:7e86f4631795d42aeeb3fe016951c870ebab3fe41927ac40a66a420296dbe3c9
    certainty: static
edges:
  - type: related_to
    to: bawan.derivatives.payoff-tool
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: P1 roadmap Task 1 impl-note（edges 回 requirement）
  - at: 2026-12-24
    by: sensei
    action: transition
    note: 使用者 review ok（m02133）：實作位置 citation verified。
---

