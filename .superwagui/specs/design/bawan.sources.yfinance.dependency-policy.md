---
id: bawan.sources.yfinance.dependency-policy
type: design-decision
ears: ubiquitous
status: generated
nature: technical
origin: inferred
confidence: 0.85
title: "yfinance 升主依賴（my-call #1，未遭否決）"
sources:
  - path: pyproject.toml
    startLine: 6
    endLine: 32
    digest: sha256:6990cc310f120ea626ad3d90352318d52dedad217d0966f50463ef025e3b8d98
    certainty: static
  - path: docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md
    startLine: 162
    endLine: 162
    digest: sha256:c0a55b76a8d757fe4f81fe6a62805869d68727bb98d7db183552c68c41242b64
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

THE pyproject.toml [project.dependencies] SHALL 加入 yfinance（與 httpx 同層、升主依賴）；wheel 僅包 bawan/、不受影響。替代方案（留 [brokerflow] 式 extra＋無 yfinance 時 fallback）未採用——用戶未否決本項預設。