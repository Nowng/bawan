# Task ledger

## Preflight findings (2026-12-23)
- [x] Plan :1038 引用 pyproject.toml 行號 :82-85 是「Technical layers」契約(錯位);實作目標為「Bawan portfolio layers」契約(:116-124)。plan 已改為按契約名稱定位。
- [x] 設計文件寫 service_risk.py 新方法;代碼證據 support plan 的 service.py(PortfolioService,session factory 持有者,檔尾 :455 get_risk_alerts)。以 plan 為準。
- [x] tests/portfolio/test_tools.py 無現存工具總數斷言;plan Task 6「25 tools」為資訊性,實作以實際測試為準。
- [x] BASE = 95fd219 (P5, pre-plan);branch = 2026-12-23-portfolio-risk-persistence。

## Tasks
| Task | 範圍 | 共享檔案 | 狀態 |
|---|---|---|---|
| 1 | types.py 三 model | types.py | complete (95fd219..8c7eae8, review clean — Approved, 2 Minor spec-level) |
| 2 | data.py 兩表 | data.py(與 3/4 共享,序進) | pending |
| 3 | data.py CRUD helpers | data.py | pending |
| 4 | data.py _extract_target_key | data.py | pending |
| 5 | service.py 三方法 | service.py | pending |
| 6 | tools_risk.py + wiring + layers + test | tools_risk.py(新), tools.py, __init__.py, pyproject.toml, test_tools.py | pending |
| 7 | 全量 regression | tests/macro/test_tools_registration.py( regression 修正) | complete (9ae04ce — 3440 pass non-integration, 212/8 integration, 13/13 contracts, ruff clean; 1 regression found & fixed: macro global tool count 261→264) |
