---
id: bawan.macro.twei-merge.repo-freeze
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: twei merge — twei repo 凍存歸檔
sources:
  - path: docs/design/2026-12-17-bawan-twei-merge-plan.md
    startLine: 1
    endLine: 127
    digest: sha256:dd671503a5855d8d8824b13302ceab81ce63eb22ed0a38fac1fde7b4645da4a7
    certainty: static
edges: []
review:
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 7): freeze executed after merge lands;
      twei history preserved in place at stock/twei."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
---

twei repo SHALL 凍存歸檔（用戶決定③）：git tag archive/frozen-031701e＋README 頂部歸檔註記（唯讀）；其 specs/、facts/、runs/ 保留作為歷史記錄（stock store 只新建 bawan.macro.twei-merge.* 節點描述合併後行為，不搬 twei specs originals）；程式碼以 copy＋attribution 進入 bawan-mcp；spike/ 不搬移。