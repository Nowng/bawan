---
id: bawan.tech-debt.p0.unify-finmind-resolver
type: requirement
ears: optional
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: 合并 FINMIND token resolver
sources:
  - path: bawan/research/config.py
    startLine: 102
    endLine: 106
    digest: sha256:3071f11b46b9f8cbdc6c52a36a0a15479bd1c2aa2eaec729b03a525de9be6f4f
    certainty: static
  - path: bawan/derivatives/options/live_source.py
    startLine: 154
    endLine: 156
    digest: sha256:22e2c2e8c6fa2a8cbb8e476b5554dc01861188ccb1197b65e5871a7dcace70a5
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-6）
---

WHERE research config 與 derivatives options live_source 需解析 FINMIND API token，THE SYSTEM SHALL 使用單一共享 resolver（bawan/research/config.py:105 `_resolve_finmind_api_token() -> SecretStr|None` 與 bawan/derivatives/options/live_source.py:155 `_resolve_finmind_token() -> str|None` 合并），回傳 `SecretStr`、call site 自行 unwrap——消除重複實作，解析行為不變。