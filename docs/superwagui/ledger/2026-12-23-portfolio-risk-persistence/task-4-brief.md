> **From the plan header.** Its Global Constraints bind this task. The
> rest is context for the whole plan, not work for this task: your
> requirements are the Task 4 section after the line of dashes.

# Portfolio Risk Persistence Implementation Plan

**Goal:** 把 risk 引擎的輸出持久化到 SQLite,新增 snapshot 趨勢查詢、每日告警去重、ack 工作流三個 MCP 工具。

**Architecture:** data.py 加兩張表(pf_risk_snapshots append-only、pf_risk_alerts 每日 upsert+ack)+五個 helper(_extract_target_key + 四個 CRUD);service.py 加三個 orchestration 方法(save_risk_snapshot / get_alert_history / acknowledge_risk_alert,沿用 read/write session 模式);新檔 tools_risk.py 放三個工具函數(自有 configure/register,跟 tools_journal.py 模式);types.py 加三個 Pydantic model。service_risk.py 不改動(純計算函數已足夠)。

**Tech Stack:** Python ≥3.12、SQLAlchemy Core(Table/Metadata,非 ORM)、Pydantic v2、pytest、FastMCP ToolRegistrar、import-linter layers 契約。

**Spec:** `docs/superpowers/specs/2026-12-23-portfolio-risk-persistence-design.md`(commit 01e7c66,已核准)

**環境注意:** 一律用 `.venv/bin/ruff`(0.17.1);測試指令前綴 `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest`。portfolio 測試目錄是 `tests/portfolio/`(設計文件誤寫 tests/unit/,以實際慣例為準)。

---

## File Structure

| 檔案 | 動作 | 職責 |
|---|---|---|
| `bawan/portfolio/types.py` | 修改 | +RiskSnapshotSaved、+RiskAlertRecord、+AlertHistoryResult |
| `bawan/portfolio/data.py` | 修改 | +PF_RISK_SNAPSHOTS、+PF_RISK_ALERTS 表;+_extract_target_key、+insert_risk_snapshot、+upsert_risk_alerts、+list_alert_history、+acknowledge_alert |
| `bawan/portfolio/service.py` | 修改 | +save_risk_snapshot、+get_alert_history、+acknowledge_risk_alert(PortfolioService 方法) |
| `bawan/portfolio/tools_risk.py` | 新增 | 三個工具函數 + configure/register |
| `bawan/portfolio/tools.py` | 修改 | register() 尾端呼叫 tools_risk.register(registrar)(避免 505 行檔再膨脹,函數本体在 tools_risk.py) |
| `bawan/portfolio/__init__.py` | 修改 | wiring:import tools_risk + configure(portfolio) |
| `pyproject.toml` | 修改 | importlinter tools 層 colon 列加 tools_risk |
| `tests/portfolio/test_data.py` | 修改 | 新表 CRUD/upsert/ack 重置測試 |
| `tests/portfolio/test_service.py` | 修改 | service 三方法測試(StubMarketData) |
| `tests/portfolio/test_tools.py` | 修改 | _EXPECTED_TOOL_NAMES 22→25、StubService +3、annotation 測試 |

**執行順序:** Task 1(types)→ Task 2(data 表)→ Task 3(data CRUD helper)→ Task 4(_extract_target_key)→ Task 5(service)→ Task 6(tools_risk + wiring + layers 契約)→ Task 7(全量 regression)。每個 Task 內 TDD:先寫失敗測試→實作→過→commit。

---

### Task 4: data.py `_extract_target_key` helper

**Files:**
- Modify: `bawan/portfolio/data.py`(helper 區,insert_risk_snapshot 之前)
- Test: `tests/portfolio/test_data.py`

**架構決定:** `_extract_target_key` 放 data.py 模組級私有函數(純字串邏輯)。data.py import service_risk 會違反 layers 契約(data 層 < service 層),所以不从 service_risk import。Task 3 的 upsert_risk_alerts 直接用這個同模組函數。

- [ ] **Step 1: 寫失敗測試**

```python
def test_extract_target_key_fallback_chain():
    from bawan.portfolio.data import _extract_target_key
    assert _extract_target_key({"ticker": "2330"}) == "2330"
    assert _extract_target_key({"sector": "Technology"}) == "Technology"
    assert _extract_target_key({"loss_pct": 0.2}) == "portfolio"
    assert _extract_target_key({}) == "portfolio"
```

- [ ] **Step 2: 跑測試確認失敗**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_data.py -q -k extract_target`
Expected: ImportError。

- [ ] **Step 3: 實作**

在 `bawan/portfolio/data.py` 加(放在 insert_risk_snapshot 之前):

```python
def _extract_target_key(details: dict) -> str:
    """Derive a dedup target key from alert details; fall back to 'portfolio'."""
    for key in ("ticker", "sector", "position_id"):
        value = details.get(key)
        if value:
            return str(value)
    return "portfolio"
```

- [ ] **Step 4: 跑測試確認通過**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_data.py -q`
Expected: 全 PASS。

- [ ] **Step 5: Commit**

```bash
git add bawan/portfolio/data.py tests/portfolio/test_data.py
git commit -m "feat(portfolio): add _extract_target_key for alert dedup"
```

---

