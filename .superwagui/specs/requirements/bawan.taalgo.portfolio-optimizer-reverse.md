---
id: bawan.taalgo.portfolio-optimizer-reverse
type: requirement
ears: state
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: TA/algo — Phase 2b：portfolio_optimize PyPortfolioOpt 優化器逆向
sources:
  - path: docs/design/2026-12-18-bawan-phase2-plan.md
    startLine: 65
    endLine: 89
    digest: sha256:2a96678c0dd4fdc15b31f497b0f830f6d6784c03ccf0cf95ea23084ebcf8ef97
    certainty: static
  - path: .venv/lib/python3.13/site-packages/pypfopt/efficient_frontier/efficient_frontier.py
    startLine: 15
    endLine: 460
    digest: sha256:9df5050e105357b9ccf7b9353a555af7581e978db9d12651d1cc80a29e23a059
    certainty: static
  - path: .venv/lib/python3.13/site-packages/pypfopt/base_optimizer.py
    startLine: 25
    endLine: 122
    digest: sha256:f532478b554c17f69ea6ac5874909df7b250bc0b002b75206f2b2d935b5e7663
    certainty: static
  - path: .venv/lib/python3.13/site-packages/pypfopt/expected_returns.py
    startLine: 29
    endLine: 38
    digest: sha256:6b0278d528e8396defa0204f38dcfec6a6a0b0cba23904efef3d38b4c662220d
    certainty: static
  - path: .venv/lib/python3.13/site-packages/pypfopt/risk_models.py
    startLine: 150
    endLine: 176
    digest: sha256:a9c3b814c68658312460fb390611bae27e3949dec98dbfe31e10132a6543673e
    certainty: static
  - path: .venv/lib/python3.13/site-packages/pypfopt/hierarchical_portfolio.py
    startLine: 25
    endLine: 204
    digest: sha256:c04293ceafe7b5a5b8c7a60c5d20cf2ec15471408f9961fe9c0f9f5dc9e4a3ec
    certainty: static
edges: []
review:
  - at: 2026-12-18
    by: agent
    action: create
    note: §2B 前置 gate：PyPortfolioOpt 4
      優化器（max_sharpe/min_volatility/efficient_risk/HRP）＋輸入管線＋solver 契約逆向；送用戶
      confirm gate。
  - at: 2026-12-18
    by: user
    action: transition
    note: 使用者裁示確認（m17887）。
  - at: 2027-01-01
    by: agent
    action: edit
    note: Re-anchor 三筆 pypfopt 引用：去除引用範圍尾部空行（base_optimizer
      [25,124]→[25,122]、expected_returns [29,40]→[29,38]、risk_models
      [150,178]→[150,176]），digest 同步更新。規格內容未變。原因：drift 後端計算 digest
      前裁剪尾部空行、citations 後端不裁剪，原引用（含尾部空行）被 drift 誤判為 changed；re-anchor 後兩後端一致。
---

