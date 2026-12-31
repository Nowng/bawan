---
id: bawan.tech-debt.p0.unify-finmind-resolver
type: requirement
ears: optional
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: 合并 FINMIND token resolver
sources:
  - path: bawan/platform/finmind_token.py
    startLine: 21
    endLine: 28
    digest: sha256:12036b9d829ab30813a959329e23b71a3fd488fad2fb91438e4219bc2c9222aa
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-6）
  - at: 2026-12-30
    by: agent
    action: edit
    note: "2026-12-30: T3 implemented — removed duplicate resolvers
      (research/config.py _resolve_finmind_api_token @102-106,
      derivatives/options/live_source.py _resolve_finmind_token @154-156);
      shared bawan/platform/finmind_token.py resolve_finmind_token() ->
      SecretStr|None added (config.py finmind_api_token default_factory;
      live_source.py unwraps at call site). Citations re-anchored to the shared
      resolver. Behavior unchanged."
  - at: 2026-12-31
    by: Nowng
    action: transition
    note: T1–T16 實作完成、結果與設計一致；Nowng 裁示轉入審查隊列
  - at: 2026-12-31
    by: Nowng
    action: transition
    note: 全量驗證綠（pytest 3727 passed、lint-imports 13 KEPT、ruff clean、mypy 0
      errors、citations 808/808、drift 0）；Nowng 裁示 confirm 2026-12-31
---

WHERE research config 與 derivatives options live_source 需解析 FINMIND API token，THE SYSTEM SHALL 使用單一共享 resolver（bawan/research/config.py:105 `_resolve_finmind_api_token() -> SecretStr|None` 與 bawan/derivatives/options/live_source.py:155 `_resolve_finmind_token() -> str|None` 合并），回傳 `SecretStr`、call site 自行 unwrap——消除重複實作，解析行為不變。