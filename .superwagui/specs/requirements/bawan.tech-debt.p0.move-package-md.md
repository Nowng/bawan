---
id: bawan.tech-debt.p0.move-package-md
type: requirement
ears: optional
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: package 內 .md 搬遷 docs/（33 個，runtime 資產例外）
sources:
  - path: docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md
    startLine: 70
    endLine: 70
    digest: sha256:3f62e46f0237f56190aef875f36b5c704a8eb0e992b448c67bcd29c1753dce95
    certainty: static
  - path: bawan/evals/tool_surface/agent_trace.py
    startLine: 25
    endLine: 25
    digest: sha256:31701891196b39cb92e11d9535a06f3b340f6562de3d14af1369aac47f8a1823
    certainty: static
  - path: bawan/evals/tool_surface/agent_trace.py
    startLine: 160
    endLine: 193
    digest: sha256:cd170a283e567636ff59fa3d248c5c3b2680c73a8f7dea5c4a140f9e8699c1cd
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-7）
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

WHERE 33 個 human-facing .md 文件位於 package 內（bawan/ 根之 p3*/p4*/followup-*/twei-merge-report.md 等，例外：`bawan/evals/tool_surface/agent/bawan-eval-client.md` 為執行期資產——agent_trace.py:25,177 執行時讀取、不搬），THE SYSTEM SHALL 搬遷至 `docs/` 並同步重錨 spec citation 路徑與 code 註解引用；搬遷不得 break evals CLI（3692 tests green）。