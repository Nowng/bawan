---
id: bawan.taalgo.screening-universe-fix
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.95
title: TA/algo — Phase 1b：篩選 universe 修復（幽靈工具＋md_stocks 寫入器）
sources:
  - path: docs/design/2026-12-18-bawan-ta-algo-roadmap-plan.md
    startLine: 1
    endLine: 106
    digest: sha256:86d561d6bc8cf22bd673aef5422a92ed6162db604de0bfb9e655dff58f74caf5
    certainty: static
  - path: bawan/market_data/history/price_history.py
    startLine: 83
    endLine: 123
    digest: sha256:b8aca73e4093da2be06fba5eb3a2da996240811c5bbdfbfad5323be102f3c3b9
    certainty: static
  - path: bawan/market_data/services/price_history.py
    startLine: 61
    endLine: 227
    digest: sha256:0ec14dbdcae668662894e9d55833d2b0980f1210aed16557dcd5bf4a98ea100e
    certainty: static
  - path: bawan/screening/data.py
    startLine: 91
    endLine: 139
    digest: sha256:c5c3606121eb2f702a5588c0149ccbfc0547506a3c1e1d198eb33955b0185157
    certainty: static
  - path: bawan/market_data/universe.py
    startLine: 28
    endLine: 38
    digest: sha256:83e888f8e41b7cb7977f00d1059bf792fd43e07088ccbb5b18e7d0c3965e135e
    certainty: static
  - path: bawan/screening/tools.py
    startLine: 24
    endLine: 34
    digest: sha256:15d6469090f32331202db2d48c34c0b5386874a0a0f145027d4fa2a3d5c709d2
    certainty: static
  - path: bawan/portfolio/market_adapter.py
    startLine: 62
    endLine: 183
    digest: sha256:d6e25185830bdfb81cd56f80c913fbcf8aeaaaedb27c7749d7bd9df73f4ecade
    certainty: static
edges: []
review:
  - at: 2026-12-18
    by: agent
    action: create
    note: Roadmap Phase 1b；逆向來源本地 maverick-mcp。
  - at: 2026-12-18
    by: agent
    action: transition
    note: 六裁決已拍板（m15401），送審。
  - at: 2026-12-18
    by: user
    action: transition
    note: 使用者裁示確認（m15494）。
  - at: 2026-12-18
    by: agent
    action: create
    note: Roadmap Phase 1b；逆向來源本地 maverick-mcp。
  - at: 2026-12-18
    by: agent
    action: transition
    note: 六裁決已拍板（m15401），送審。
  - at: 2026-12-18
    by: user
    action: transition
    note: 使用者裁示確認（m15494）。
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
  - at: 2026-12-31
    by: agent
    action: edit
    note: 重錨定：PortfolioMarketData 類別因 T14 接線重構平移＋改寫，[54,159]→[62,183]（類別全段），EARS 本文不變
---

