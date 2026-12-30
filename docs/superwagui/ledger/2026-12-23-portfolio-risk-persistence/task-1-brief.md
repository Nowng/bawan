> **From the plan header.** Its Global Constraints bind this task. The
> rest is context for the whole plan, not work for this task: your
> requirements are the Task 1 section after the line of dashes.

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

### Task 1: types.py 三個新 Pydantic model

**Files:**
- Modify: `bawan/portfolio/types.py`(RiskAlertsResult 類別之後,約 :175 附近插入)
- Test: `tests/portfolio/test_types.py`

- [ ] **Step 1: 寫失敗測試**

在 `tests/portfolio/test_types.py` 加:

```python
def test_risk_snapshot_saved_defaults():
    from bawan.portfolio.types import RiskSnapshotSaved
    snap = RiskSnapshotSaved(
        snapshot_id="uuid-1",
        captured_at="2026-12-23T15:00:00+00:00",
        total_value=1000.0,
        max_sector_pct=0.35,
        portfolio_var_95=12.5,
        portfolio_var_99=20.0,
        total_pnl=50.0,
        position_count=3,
        alerts_upserted=2,
        alerts_deduped=1,
    )
    assert snap.snapshot_id == "uuid-1"
    assert snap.alerts_deduped == 1


def test_risk_alert_record_optional_ack():
    from bawan.portfolio.types import RiskAlertRecord
    rec = RiskAlertRecord(
        id="uuid-2",
        portfolio_id="uuid-1",
        alert_type="concentration",
        target_key="Technology",
        alert_date="2026-12-23",
        severity="warning",
        message="Sector 'Technology' represents 35.0% ...",
        details={"sector": "Technology", "pct": 0.35},
        created_at="2026-12-23T15:00:00+00:00",
        updated_at="2026-12-23T15:00:00+00:00",
    )
    assert rec.acknowledged_at is None
    assert rec.acknowledged_by is None


def test_alert_history_result_carries_list():
    from bawan.portfolio.types import AlertHistoryResult
    result = AlertHistoryResult(alert_count=0, alerts=[])
    assert result.alert_count == 0
    assert result.alerts == []
```

- [ ] **Step 2: 跑測試確認失敗**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_types.py -q`
Expected: 3 個 ImportError/AttributeError 失敗(RiskSnapshotSaved 不存在)。

- [ ] **Step 3: 實作**

在 `bawan/portfolio/types.py` RiskAlertsResult 之後加三個 class(注意檔案 docstring 有「verbatim port」註記,新增加需附註「bawan addition: risk persistence models, not in upstream maverick」):

```python
class RiskSnapshotSaved(BaseModel):
    """Result of persisting one risk snapshot (bawan addition)."""

    snapshot_id: str
    captured_at: str
    total_value: float
    max_sector_pct: float
    portfolio_var_95: float
    portfolio_var_99: float
    total_pnl: float
    position_count: int
    alerts_upserted: int
    alerts_deduped: int


class RiskAlertRecord(BaseModel):
    """One persisted pf_risk_alerts row (bawan addition)."""

    id: str
    portfolio_id: str
    alert_type: str
    target_key: str
    alert_date: str
    severity: str
    message: str
    details: dict[str, Any]
    created_at: str
    updated_at: str
    acknowledged_at: str | None = None
    acknowledged_by: str | None = None


class AlertHistoryResult(BaseModel):
    """Carrier for alert history queries (bawan addition)."""

    alert_count: int
    alerts: list[RiskAlertRecord]
```

- [ ] **Step 4: 跑測試確認通過**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_types.py -q`
Expected: PASS。

- [ ] **Step 5: Commit**

```bash
git add bawan/portfolio/types.py tests/portfolio/test_types.py
git commit -m "feat(portfolio): add risk persistence pydantic models"
```

---

