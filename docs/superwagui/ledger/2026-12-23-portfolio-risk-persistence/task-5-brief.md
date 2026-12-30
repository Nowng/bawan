> **From the plan header.** Its Global Constraints bind this task. The
> rest is context for the whole plan, not work for this task: your
> requirements are the Task 5 section after the line of dashes.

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

### Task 5: service.py 三個 orchestration 方法

**Files:**
- Modify: `bawan/portfolio/service.py`(get_risk_alerts 之後,檔尾)
- Test: `tests/portfolio/test_service.py`

**模式**:沿用 add_position 的 read/write session 模式。save_risk_snapshot = pre-read(positions+prices)→ compute dashboard+alerts → write transaction(lock_portfolio + insert snapshot + upsert alerts)。list/ack 用 read_only_session_scope / session_scope。

**命名決定(避免方法名与 data 函數同名衝突遞迴)**:service 方法取名 `save_risk_snapshot` / `get_alert_history` / `acknowledge_risk_alert`;data 函數保持 `insert_risk_snapshot` / `upsert_risk_alerts` / `list_alert_history` / `acknowledge_alert`。

- [ ] **Step 1: 寫失敗測試**

在 `tests/portfolio/test_service.py` 加(参考既有 fixture 模式:DatabaseSettings(url=sqlite tmp)→create_engine_from_settings→ensure_schema(engine,METADATA)→PortfolioService(engine, StubMarketData(...))):

```python
import asyncio
from decimal import Decimal


async def test_save_risk_snapshot_persists_row(tmp_path):
    from bawan.platform.config import DatabaseSettings
    from bawan.platform.db import create_engine_from_settings, ensure_schema
    from bawan.portfolio.data import METADATA, PF_RISK_SNAPSHOTS
    from bawan.portfolio.service import PortfolioService
    from sqlalchemy import select

    settings = DatabaseSettings(url=f"sqlite:///{tmp_path}/risk.db", use_pooling=True)
    engine = create_engine_from_settings(settings)
    ensure_schema(engine, METADATA)
    service = PortfolioService(engine, StubMarketData(quotes={"AAPL": 150.0}))

    await service.add_position(
        user_id="default", portfolio_name="default", ticker="AAPL",
        shares=Decimal("10"), average_cost_basis=Decimal("100"),
    )
    result = await service.save_risk_snapshot(user_id="default", portfolio_name="default")
    assert result.position_count == 1
    assert result.snapshot_id
    with service._session_factory() as session:
        rows = session.execute(select(PF_RISK_SNAPSHOTS)).mappings().all()
    assert len(rows) == 1


async def test_save_risk_snapshot_appends_but_alerts_dedupe(tmp_path):
    """同日兩筆 snapshot 各自 append(append-only);同 alert 同日去重。"""
    # 建 service + position(同上),save 兩次
    # assert: PF_RISK_SNAPSHOTS 2 列;PF_RISK_ALERTS 同 (type,target,date) 仅 1 列,
    #         第二筆 alerts_deduped >= 第一筆 alerts_upserted 中重复者


async def test_get_alert_history_via_service(tmp_path):
    # save 一次产生 alert 后:
    # result = await service.get_alert_history("default", "default")
    # assert isinstance(result, AlertHistoryResult); result.alert_count == len(result.alerts)
    # 帶 filters: alert_type="concentration" / unacked_only=True / date_from / date_to / limit


async def test_acknowledge_risk_alert_via_service(tmp_path):
    # save 产生 alert 后:
    # history = await service.get_alert_history("default", "default")
    # rec = await service.acknowledge_risk_alert("default", "default", history.alerts[0].id, "reviewer")
    # assert rec.acknowledged_by == "reviewer" and rec.acknowledged_at
    # 再 get_alert_history(unacked_only=True) 看不到该 alert
    # 不存在的 id → None
```

(完整 body 由實作者依既有 test_service.py fixture 補全;上方为骨架与斷言方向。async 測試需確認 pytest asyncio mode — 跟隨檔內既有 async 測試的 marker/模式。)

- [ ] **Step 2: 跑測試確認失敗**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_service.py -q -k "risk_snapshot or alert_history or acknowledge_risk"`
Expected: AttributeError(save_risk_snapshot 不存在)。

- [ ] **Step 3: 實作**

`bawan/portfolio/service.py` import 區擴充:
- :40 data import 列加 `insert_risk_snapshot, upsert_risk_alerts, list_alert_history, acknowledge_alert, lock_portfolio, get_or_create_portfolio`(lock_portfolio/get_or_create_portfolio 若已 import 则沿用)
- types import 加 `RiskSnapshotSaved, RiskAlertRecord, AlertHistoryResult`

get_risk_alerts 方法之後加三個方法:

```python
    async def save_risk_snapshot(
        self, user_id: str, portfolio_name: str
    ) -> RiskSnapshotSaved:
        """Capture current risk state: append snapshot + upsert today's alerts."""
        await self._ensure_schema()
        positions = await self._read_positions(user_id, portfolio_name)
        prices = await self._fetch_quote_prices([p.ticker for p in positions])
        dashboard = service_risk.get_risk_dashboard(positions, prices, self._settings)
        alerts_result = service_risk.get_risk_alerts(positions, prices, self._settings)
        alert_date = date.today()

        def _write() -> RiskSnapshotSaved:
            with session_scope(self._session_factory, sqlite_immediate=True) as session:
                portfolio_id = lock_portfolio(session, user_id, portfolio_name)
                snapshot_id = insert_risk_snapshot(session, portfolio_id, dashboard)
                upserted, deduped = upsert_risk_alerts(
                    session, portfolio_id, alerts_result.alerts, alert_date
                )
            return RiskSnapshotSaved(
                snapshot_id=str(snapshot_id),
                captured_at=datetime.now(UTC).isoformat(),
                total_value=dashboard.total_value,
                max_sector_pct=dashboard.max_sector_pct,
                portfolio_var_95=dashboard.portfolio_var_95,
                portfolio_var_99=dashboard.portfolio_var_99,
                total_pnl=dashboard.total_pnl,
                position_count=dashboard.position_count,
                alerts_upserted=upserted,
                alerts_deduped=deduped,
            )

        return await asyncio.to_thread(_write)

    async def get_alert_history(
        self,
        user_id: str,
        portfolio_name: str,
        alert_type: str | None = None,
        severity: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        unacked_only: bool = False,
        limit: int = 50,
    ) -> AlertHistoryResult:
        """Query persisted risk alert history."""
        await self._ensure_schema()

        def _read() -> AlertHistoryResult:
            with read_only_session_scope(self._session_factory) as session:
                portfolio_id = get_or_create_portfolio(session, user_id, portfolio_name)
                records = list_alert_history(
                    session,
                    portfolio_id,
                    alert_type=alert_type,
                    severity=severity,
                    date_from=date_from,
                    date_to=date_to,
                    unacked_only=unacked_only,
                    limit=limit,
                )
            return AlertHistoryResult(alert_count=len(records), alerts=records)

        return await asyncio.to_thread(_read)

    async def acknowledge_risk_alert(
        self, user_id: str, portfolio_name: str, alert_id: str, acknowledged_by: str
    ) -> RiskAlertRecord | None:
        """Acknowledge one persisted alert row."""
        await self._ensure_schema()

        def _write() -> RiskAlertRecord | None:
            import uuid as _uuid

            with session_scope(self._session_factory, sqlite_immediate=True) as session:
                lock_portfolio(session, user_id, portfolio_name)
                return acknowledge_alert(session, _uuid.UUID(alert_id), acknowledged_by)

        return await asyncio.to_thread(_write)
```

注意:
- `acknowledge_risk_alert` 方法內呼叫 `acknowledge_alert(session, ...)` 是 data 函數(方法名不同,不遞迴)。
- `get_alert_history` 方法內呼叫 `list_alert_history(...)` 是 data 函數(方法名不同,不遞迴)。
- alert_id 非法 UUID 時 `_uuid.UUID()` 会 raise ValueError — 工具層负责 catching(見 Task 6)。
- datetime/date/UTC/asyncio import 確認服務檔頂部已有(:28-29)。

- [ ] **Step 4: 跑測試確認通過**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_service.py -q`
Expected: 全 PASS。

- [ ] **Step 5: Commit**

```bash
git add bawan/portfolio/service.py tests/portfolio/test_service.py
git commit -m "feat(portfolio): add risk snapshot save, alert history, and ack service methods"
```

---

