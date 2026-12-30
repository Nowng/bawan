---
id: bawan.tech-debt.p0.type-annotations
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: 補齊型別註解缺口
sources:
  - path: bawan/research/__init__.py
    startLine: 155
    endLine: 155
    digest: sha256:3e14ad78413d28700912b00e4bb1ade4ebd22a9c0471d930fa6d4aae3f45f8c8
    certainty: static
  - path: bawan/macro/sync.py
    startLine: 110
    endLine: 110
    digest: sha256:9a315906eb1bc104391a5fc273e49b05f9d10203f053b2349dc32ed5652ec53c
    certainty: static
  - path: bawan/macro/sync.py
    startLine: 135
    endLine: 135
    digest: sha256:49d24af3e4d872fa2c9c5d7df87356e658e523a4196c547c7fc7d2b4ff6ca5b2
    certainty: static
  - path: bawan/macro/sync.py
    startLine: 213
    endLine: 213
    digest: sha256:0ae745a4bfb69a5fd4c811515430ed6936fd887fb43b3cc1fb033c4b35321787
    certainty: static
  - path: bawan/macro/sync.py
    startLine: 240
    endLine: 240
    digest: sha256:8804605d0cc478e2a47fe48df176e265759f7d6a785f7577c461610755386fd2
    certainty: static
  - path: bawan/platform/validation.py
    startLine: 91
    endLine: 91
    digest: sha256:e24921d9d72874be93470ae198e8e149d48f4b902e63ec96f0899b785c4f50a4
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-10）
---

research domain 的 `register_tools`（bawan/research/__init__.py:155，唯一無註解的 domain register_tools）、macro/sync.py:110,135,213,240 的 conn 參數、platform/validation.py:91 的 `on_call_tool` shall 具備型別註解，與其余 domain 签名一致——零行為變更。