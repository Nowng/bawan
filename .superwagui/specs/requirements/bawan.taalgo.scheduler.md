---
id: bawan.taalgo.scheduler
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: TA/algo — Phase 3d：排程器（行程內 APScheduler＋CLI one-shot）
sources:
  - path: docs/design/2026-12-18-bawan-ta-algo-roadmap-plan.md
    startLine: 1
    endLine: 106
    digest: sha256:86d561d6bc8cf22bd673aef5422a92ed6162db604de0bfb9e655dff58f74caf5
    certainty: static
  - path: bawan/market_data/universe.py
    startLine: 28
    endLine: 38
    digest: sha256:83e888f8e41b7cb7977f00d1059bf792fd43e07088ccbb5b18e7d0c3965e135e
    certainty: static
edges: []
review:
  - at: 2026-12-18
    by: agent
    action: create
    note: Roadmap Phase 3d；裁示 m15401#5。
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
    action: note
    note: "§3D 實作完成（用戶裁示：最小可用＋in-memory＋同步
      task）。bawan/platform/scheduler.py（JobRecord＋SchedulerService：register_task
      白名單內建
      noop、add/remove/list/run_now、misfire_grace_time=300、coalesce、max_instance\
      s=1、例外吸收進 last_error）＋bawan/scheduler/ 4 支 async
      tools（scheduler_add_job/list_jobs/remove_job/run_now；選裝 extra [scheduler]
      APScheduler>=3.11,<4，缺席零註冊＋warning）；registry SOURCE_TAGS 加
      bawan.scheduler: frozenset()。測試 23 支；全量 3226 passed；lint-imports 11/0；工具總數
      246→250（README＋skills §16＋FEATURE-MAP P 節）。延伸項：JSON
      快照持久化、AsyncIOScheduler、task 註冊 API 暴露為 MCP
      tool。ledger：bawan/2026-12-18-bawan-phase3-ledger.md。"
---

