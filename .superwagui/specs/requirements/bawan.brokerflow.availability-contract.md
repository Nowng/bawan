---
id: bawan.brokerflow.availability-contract
type: requirement
ears: state
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: Brokerflow Extra Availability Contract
sources:
  - path: bawan/brokerflow/__init__.py
    startLine: 36
    endLine: 67
    digest: sha256:04e64fffa2d166278cf6f2d7ed34bd6efa502482667b3d24334c77b63168be73
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md（用戶核准；r1=05eea73）
---

WHILE the brokerflow extra (ddddocr) is absent, THE BROKERFLOW PACKAGE SHALL register zero tools and emit exactly one clear warning at registration — brokerflow tools not registered: brokerflow extra missing (pip install 'bawan-mcp[brokerflow]') — and SHALL NEVER raise during registration, following the scheduler availability contract in bawan/scheduler/tools.py.