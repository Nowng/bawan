---
id: bawan.tech-debt.p0.move-package-md
type: requirement
ears: optional
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: package 內 .md 搬遷 docs/（33 個，runtime 資產例外）
sources: []
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-7）
---

WHERE 33 個 human-facing .md 文件位於 package 內（bawan/ 根之 p3*/p4*/followup-*/twei-merge-report.md 等，例外：`bawan/evals/tool_surface/agent/bawan-eval-client.md` 為執行期資產——agent_trace.py:25,177 執行時讀取、不搬），THE SYSTEM SHALL 搬遷至 `docs/` 並同步重錨 spec citation 路徑與 code 註解引用；搬遷不得 break evals CLI（3692 tests green）。