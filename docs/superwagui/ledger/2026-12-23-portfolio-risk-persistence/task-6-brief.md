> **From the plan header.** Its Global Constraints bind this task. The
> rest is context for the whole plan, not work for this task: your
> requirements are the Task 6 section after the line of dashes.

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

### Task 6: tools_risk.py 三個工具 + wiring + layers 契約

**Files:**
- Create: `bawan/portfolio/tools_risk.py`
- Modify: `bawan/portfolio/tools.py`(register() 尾端)、`bawan/portfolio/__init__.py`(wiring)、`pyproject.toml`(layers 契約)
- Test: `tests/portfolio/test_tools.py`

- [ ] **Step 1: 寫失敗測試**

在 `tests/portfolio/test_tools.py`:

1. `_EXPECTED_TOOL_NAMES`(:1236)加三名 → 25 個:
```python
    "portfolio_risk_snapshot_save",
    "portfolio_risk_alerts_list",
    "portfolio_risk_alert_acknowledge",
```
2. 測試名 `test_register_attaches_twenty_two_tools`(:1279)改名 `test_register_attaches_twenty_five_tools`(斷言不變,仍 == _EXPECTED_TOOL_NAMES)。
3. `_READ_ONLY_NAMES`(:~1265)加 `"portfolio_risk_alerts_list"`。
4. StubService(:354)加三個方法+記錄欄位:
```python
        # __init__ 加:
        self.risk_snapshot_save_calls = []
        self.alert_history_calls = []
        self.acknowledge_risk_alert_calls = []
        self.risk_snapshot_result = _risk_snapshot_saved()   # 模組層 helper,見下
        self.alert_history_result = _alert_history_result()
        self.acknowledge_risk_result = _risk_alert_record()

        # 方法:
        async def save_risk_snapshot(self, user_id, portfolio_name):
            self.risk_snapshot_save_calls.append((user_id, portfolio_name))
            return self.risk_snapshot_result

        async def get_alert_history(self, user_id, portfolio_name, **filters):
            self.alert_history_calls.append((user_id, portfolio_name, filters))
            return self.alert_history_result

        async def acknowledge_risk_alert(self, user_id, portfolio_name, alert_id, acknowledged_by):
            self.acknowledge_risk_alert_calls.append((user_id, portfolio_name, alert_id, acknowledged_by))
            return self.acknowledge_risk_result
```
5. 模組層 result helper(放 StubService 附近,用 Task 1 的 types):
```python
def _risk_snapshot_saved():
    from bawan.portfolio.types import RiskSnapshotSaved
    return RiskSnapshotSaved(
        snapshot_id="snap-1", captured_at="2026-12-23T15:00:00+00:00",
        total_value=1000.0, max_sector_pct=0.35, portfolio_var_95=12.5,
        portfolio_var_99=20.0, total_pnl=50.0, position_count=3,
        alerts_upserted=2, alerts_deduped=1,
    )


def _alert_history_result():
    from bawan.portfolio.types import AlertHistoryResult, RiskAlertRecord
    return AlertHistoryResult(
        alert_count=1,
        alerts=[RiskAlertRecord(
            id="alert-1", portfolio_id="pf-1", alert_type="concentration",
            target_key="Technology", alert_date="2026-12-23", severity="warning",
            message="msg", details={"sector": "Technology", "pct": 0.35},
            created_at="2026-12-23T15:00:00+00:00", updated_at="2026-12-23T15:00:00+00:00",
        )],
    )


def _risk_alert_record():
    from bawan.portfolio.types import RiskAlertRecord
    return RiskAlertRecord(
        id="alert-1", portfolio_id="pf-1", alert_type="concentration",
        target_key="Technology", alert_date="2026-12-23", severity="warning",
        message="msg", details={"sector": "Technology"},
        created_at="2026-12-23T15:00:00+00:00", updated_at="2026-12-23T15:00:00+00:00",
        acknowledged_at="2026-12-23T16:00:00+00:00", acknowledged_by="reviewer",
    )
```
6. 工具行為測試(跟隨檔內既有工具測試模式,_configure() + StubService):
```python
async def test_risk_snapshot_save_tool():
    service = StubService()
    _configure(service)
    result = await tools.portfolio_risk_snapshot_save(portfolio_name="default")
    assert result["status"] == "success"
    assert result["snapshot_id"] == "snap-1"
    assert service.risk_snapshot_save_calls == [("default", "default")]


async def test_risk_alerts_list_tool():
    service = StubService()
    _configure(service)
    result = await tools.portfolio_risk_alerts_list(unacked_only=True, limit=10)
    assert result["status"] == "success"
    assert result["alert_count"] == 1


async def test_risk_alert_acknowledge_tool():
    service = StubService()
    _configure(service)
    result = await tools.portfolio_risk_alert_acknowledge(alert_id="alert-1", acknowledged_by="rev")
    assert result["status"] == "success"
    assert result["acknowledged_by"] == "reviewer"


async def test_risk_alert_acknowledge_invalid_uuid():
    service = StubService()
    _configure(service)
    result = await tools.portfolio_risk_alert_acknowledge(alert_id="not-a-uuid", acknowledged_by="rev")
    assert result["status"] == "error"
```
注意:工具函數本體在 tools_risk.py,但測試透過 `tools.portfolio_risk_snapshot_save` 呼叫(因為 tools.py register 時引用 tools_risk 的函數;測試端從 tools import 或從 tools_risk import — 跟隨檔內既有 journal 工具測試的 import 模式決定。若既有 journal 測試是 `from bawan.portfolio import tools_journal` 直接測,則本測試也直接測 tools_risk。)

7. annotation 測試:
```python
async def test_risk_tools_annotations():
    mcp = FastMCP("test")
    tools.register(ToolRegistrar(mcp))
    save_tool = await mcp.get_tool(name="portfolio_risk_snapshot_save")
    assert save_tool.annotations.read_only_hint is False
    list_tool = await mcp.get_tool(name="portfolio_risk_alerts_list")
    assert list_tool.annotations.read_only_hint is True
    ack_tool = await mcp.get_tool(name="portfolio_risk_alert_acknowledge")
    assert ack_tool.annotations.read_only_hint is False
```

- [ ] **Step 2: 跑測試確認失敗**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_tools.py -q -k "risk_snapshot or risk_alerts or acknowledge or twenty_five"`
Expected: FAIL(工具未註冊/函數不存在)。

- [ ] **Step 3: 實作 tools_risk.py**

Create `bawan/portfolio/tools_risk.py`(跟隨 tools_journal.py 的自有 global 模式,避免 circular import):

```python
"""Risk-persistence MCP tool functions for the portfolio domain.

Split out of tools.py following the tools_journal.py pattern: owns a module
level _service reference set via configure() to avoid circular imports
(tools.py imports these functions at module level for registration).
"""

from __future__ import annotations

from typing import Any

from bawan.portfolio.service import PortfolioService

_service: PortfolioService | None = None


def configure(service: PortfolioService) -> None:
    global _service
    _service = service


def _require_service() -> PortfolioService:
    if _service is None:
        raise RuntimeError(
            "portfolio.tools_risk: configure(service) was not called"
        )
    return _service


async def portfolio_risk_snapshot_save(portfolio_name: str = "default") -> dict[str, Any]:
    """Capture the current risk state as a persistent snapshot and upsert today's alerts."""
    try:
        service = _require_service()
        result = await service.save_risk_snapshot("default", portfolio_name)
        return {"status": "success", **result.model_dump(mode="json")}
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "error": str(exc)}


async def portfolio_risk_alerts_list(
    unacked_only: bool = False,
    date_from: str | None = None,
    date_to: str | None = None,
    alert_type: str | None = None,
    severity: str | None = None,
    limit: int = 50,
    portfolio_name: str = "default",
) -> dict[str, Any]:
    """Query persisted risk alert history (newest first)."""
    try:
        service = _require_service()
        from datetime import date as _date

        result = await service.get_alert_history(
            "default",
            portfolio_name,
            alert_type=alert_type,
            severity=severity,
            date_from=_date.fromisoformat(date_from) if date_from else None,
            date_to=_date.fromisoformat(date_to) if date_to else None,
            unacked_only=unacked_only,
            limit=limit,
        )
        return {
            "status": "success",
            "alert_count": result.alert_count,
            "alerts": [r.model_dump(mode="json") for r in result.alerts],
        }
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "error": str(exc)}


async def portfolio_risk_alert_acknowledge(
    alert_id: str, acknowledged_by: str = "agent", portfolio_name: str = "default"
) -> dict[str, Any]:
    """Acknowledge one persisted risk alert row."""
    try:
        service = _require_service()
        record = await service.acknowledge_risk_alert(
            "default", portfolio_name, alert_id, acknowledged_by
        )
        if record is None:
            return {"status": "error", "error": f"alert {alert_id} not found"}
        return {"status": "success", **record.model_dump(mode="json")}
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "error": str(exc)}
```

注意:date_from/date_to 解析失敗会 raise ValueError → 被 except 捕获回 error(與既有工具 error 模式一致)。invalid UUID 在 service 層 `_uuid.UUID()` raise → 同樣被捕获。

**wiring 三處:**

1. `bawan/portfolio/tools.py`:
   - 頂部 import 加 `from bawan.portfolio import tools_risk`(跟 :13 tools_journal 並列)
   - `register(registrar)` 尾端(resource 註冊之前或之後皆可)加:
```python
    tools_risk.register(register)
```
   并在 tools_risk.py 加 register:
```python
_READ_ANNOTATIONS = {"read_only_hint": True}
_WRITE_ANNOTATIONS = {"read_only_hint": False, "destructive_hint": False, "idempotent_hint": False}


def register(register) -> None:
    register.tool(name=portfolio_risk_snapshot_save.__name__, annotations=_WRITE_ANNOTATIONS)(portfolio_risk_snapshot_save)
    register.tool(name=portfolio_risk_alerts_list.__name__, annotations=_READ_ANNOTATIONS)(portfolio_risk_alerts_list)
    register.tool(name=portfolio_risk_alert_acknowledge.__name__, annotations=_WRITE_ANNOTATIONS)(portfolio_risk_alert_acknowledge)
```
   (register 參數名對齊既有 registrar 用法 — 检查 tools.py register() 内 registrar.tool 的實際簽名後对齐;若 registrar 是 ToolRegistrar 物件且有 .tool(name=..., annotations=...) 方法,直接用。)

2. `bawan/portfolio/__init__.py`(:55-73 wiring 區):
```python
    from bawan.portfolio import tools_risk as portfolio_tools_risk
    ...
    portfolio_tools.configure(portfolio, journal_service=journal)
    portfolio_tools_risk.configure(portfolio)
    portfolio_tools.register(registrar)
```
   (tools_risk.register 已由 tools.register 呼叫,所以 wiring 只需 configure。)

3. `pyproject.toml` "Bawan portfolio layers are forward-only" 契約 layers 第一列(依契約名稱定位,非行號;現為 :119):
```
"bawan.portfolio.tools : bawan.portfolio.tools_journal : bawan.portfolio.tools_risk"
```
   (colon = 同層互 import 允许;tools_risk 与 tools/tools_journal 同層。)

- [ ] **Step 4: 跑測試確認通過**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_tools.py -q`
Expected: 全 PASS(25 tools)。

- [ ] **Step 5: Commit**

```bash
git add bawan/portfolio/tools_risk.py bawan/portfolio/tools.py bawan/portfolio/__init__.py pyproject.toml tests/portfolio/test_tools.py
git commit -m "feat(portfolio): add risk persistence MCP tools (snapshot save, alert list, ack)"
```

---

