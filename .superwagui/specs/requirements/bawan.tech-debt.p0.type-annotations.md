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
    endLine: 168
    digest: sha256:3d18e8055213f26a6152eebba2721d20106b4780c7ee9cfeec8761690320a218
    certainty: static
  - path: bawan/macro/sync.py
    startLine: 110
    endLine: 130
    digest: sha256:8abf1820c39f268abf1bf2dab5cbfefb1e8d39e783805eacc51aae304f479ea4
    certainty: static
  - path: bawan/macro/sync.py
    startLine: 135
    endLine: 176
    digest: sha256:7323be3627809c7e6d87ea282cc0d2288c5bc32337eea20cd8b7cb2dee1ec49e
    certainty: static
  - path: bawan/macro/sync.py
    startLine: 213
    endLine: 237
    digest: sha256:ca70e6a9f6e403e4e0c17921d4865c3f8dc2b01f24fe8d1a9db941386f24aed0
    certainty: static
  - path: bawan/macro/sync.py
    startLine: 240
    endLine: 244
    digest: sha256:e67cb7f42bf4f1c53a1875c177167492605f7e8fa64d6031ea5c27e9f7412209
    certainty: static
  - path: bawan/platform/validation.py
    startLine: 88
    endLine: 98
    digest: sha256:787a507d417706e00377f736177740bd90f61994eabcd155129462f012203f6c
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-10）
---

research domain 的 `register_tools`（bawan/research/__init__.py:155，唯一無註解的 domain register_tools）、macro/sync.py:110,135,213,240 的 conn 參數、platform/validation.py:91 的 `on_call_tool` shall 具備型別註解，與其余 domain 签名一致——零行為變更。