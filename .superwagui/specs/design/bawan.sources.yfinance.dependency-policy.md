---
id: bawan.sources.yfinance.dependency-policy
type: design-decision
ears: ubiquitous
status: generated
nature: technical
origin: inferred
confidence: 0.85
title: "yfinance 升主依賴（my-call #1，未遭否決）"
sources: []
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

THE pyproject.toml [project.dependencies] SHALL 加入 yfinance（與 httpx 同層、升主依賴）；wheel 僅包 bawan/、不受影響。替代方案（留 [brokerflow] 式 extra＋無 yfinance 時 fallback）未採用——用戶未否決本項預設。