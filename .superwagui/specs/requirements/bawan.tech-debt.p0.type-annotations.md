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
    startLine: 158
    endLine: 171
    digest: sha256:dd55ad92f46e28e96d24967263ce26e00aa62b82fe25a77e09159fec3b5eb2fa
    certainty: static
  - path: bawan/macro/sync.py
    startLine: 111
    endLine: 133
    digest: sha256:dcc241eae2117f012e61520ae71f0ddd2b72cd16b38e195b3e54ad9683004a34
    certainty: static
  - path: bawan/macro/sync.py
    startLine: 138
    endLine: 181
    digest: sha256:dcc241eae2117f012e61520ae71f0ddd2b72cd16b38e195b3e54ad9683004a34
    certainty: static
  - path: bawan/macro/sync.py
    startLine: 218
    endLine: 242
    digest: sha256:dcc241eae2117f012e61520ae71f0ddd2b72cd16b38e195b3e54ad9683004a34
    certainty: static
  - path: bawan/macro/sync.py
    startLine: 245
    endLine: 249
    digest: sha256:dcc241eae2117f012e61520ae71f0ddd2b72cd16b38e195b3e54ad9683004a34
    certainty: static
  - path: bawan/platform/validation.py
    startLine: 90
    endLine: 104
    digest: sha256:8bc1f16f6933a6ef6ebbe4de1431bba999dd5007d2ec1c44bc6d84cd66f4fe05
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-10）
---

research domain 的 `register_tools`（bawan/research/__init__.py:155，唯一無註解的 domain register_tools）、macro/sync.py:110,135,213,240 的 conn 參數、platform/validation.py:91 的 `on_call_tool` shall 具備型別註解，與其余 domain 签名一致——零行為變更。