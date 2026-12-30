> **From the plan header.** Its Global Constraints bind this task. The
> rest is context for the whole plan, not work for this task: your
> requirements are the Task 3 section after the line of dashes.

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

### Task 3: data.py 四個 CRUD helper

**Files:**
- Modify: `bawan/portfolio/data.py`(檔尾)
- Test: `tests/portfolio/test_data.py`

- [ ] **Step 1: 寫失敗測試**

在 `tests/portfolio/test_data.py` 加(用既有 factory fixture;RiskDashboard/RiskAlert 從 bawan.portfolio.types import):

```python
from datetime import date, datetime, timezone

from bawan.portfolio.types import RiskAlert, RiskDashboard


def _snapshot(**overrides):
    base = dict(
        total_value=10000.0,
        sector_concentration={"Technology": 0.5, "Finance": 0.5},
        max_sector_pct=0.5,
        portfolio_var_95=100.0,
        portfolio_var_99=180.0,
        total_pnl=250.0,
        position_count=2,
    )
    base.update(overrides)
    return RiskDashboard(**base)


def _alert(alert_type="concentration", severity="warning", target="Technology", **details):
    return RiskAlert(
        alert_type=alert_type,
        severity=severity,
        message=f"msg {target} {severity}",
        details=details or {"sector": target},
    )


def test_insert_risk_snapshot_roundtrip(factory):
    from bawan.portfolio.data import insert_risk_snapshot
    from bawan.portfolio.data import PF_RISK_SNAPSHOTS
    from sqlalchemy import select
    with factory() as session:
        pid = _create_portfolio(session)  # 用既有 helper 建 portfolio,取 id
        snap_id = insert_risk_snapshot(session, pid, _snapshot())
        session.commit()
        row = session.execute(select(PF_RISK_SNAPSHOTS)).mappings().one()
    assert str(row["id"]) == str(snap_id)
    assert float(row["total_value"]) == 10000.0
    assert row["sector_concentration"] == {"Technology": 0.5, "Finance": 0.5}
    assert row["position_count"] == 2


def test_upsert_risk_alerts_insert_then_update(factory):
    from bawan.portfolio.data import PF_RISK_ALERTS, upsert_risk_alerts
    from sqlalchemy import select
    with factory() as session:
        pid = _create_portfolio(session)
        day = date(2026, 12, 23)
        upserted, deduped = upsert_risk_alerts(session, pid, [_alert(severity="warning")], day)
        session.commit()
        assert upserted == 1 and deduped == 0
        # 同日同 key 再 upsert → 更新不新增
        upserted2, deduped2 = upsert_risk_alerts(
            session, pid, [_alert(severity="critical")], day
        )
        session.commit()
        assert upserted2 == 0 and deduped2 == 1
        rows = session.execute(select(PF_RISK_ALERTS)).mappings().all()
        assert len(rows) == 1
        assert rows[0]["severity"] == "critical"


def test_upsert_risk_alerts_ack_reset_only_on_escalation(factory):
    from bawan.portfolio.data import PF_RISK_ALERTS, upsert_risk_alerts
    from sqlalchemy import select
    with factory() as session:
        pid = _create_portfolio(session)
        day = date(2026, 12, 23)
        upsert_risk_alerts(session, pid, [_alert(severity="warning")], day)
        # 手動 ack
        from bawan.portfolio.data import acknowledge_alert
        row_id = session.execute(select(PF_RISK_ALERTS.id)).scalar_one()
        acknowledge_alert(session, row_id, "reviewer")
        session.commit()
        # warning→warning 再 upsert:ack 保持
        upsert_risk_alerts(session, pid, [_alert(severity="warning")], day)
        session.commit()
        rec = session.execute(select(PF_RISK_ALERTS)).mappings().one()
        assert rec["acknowledged_at"] is not None
        # warning→critical 升級:ack 重置為 NULL
        upsert_risk_alerts(session, pid, [_alert(severity="critical")], day)
        session.commit()
        rec = session.execute(select(PF_RISK_ALERTS)).mappings().one()
        assert rec["acknowledged_at"] is None
        assert rec["acknowledged_by"] is None


def test_list_alert_history_filters(factory):
    from bawan.portfolio.data import list_alert_history, upsert_risk_alerts
    with factory() as session:
        pid = _create_portfolio(session)
        upsert_risk_alerts(session, pid, [_alert(alert_type="concentration")], date(2026, 12, 23))
        upsert_risk_alerts(session, pid, [_alert(alert_type="drawdown", target="AAPL", ticker="AAPL")], date(2026, 12, 22))
        session.commit()
        all_rows = list_alert_history(session, portfolio_id=pid)
        assert len(all_rows) == 2
        only_23 = list_alert_history(session, portfolio_id=pid, date_from=date(2026, 12, 23))
        assert len(only_23) == 1
        only_conc = list_alert_history(session, portfolio_id=pid, alert_type="concentration")
        assert len(only_conc) == 1


def test_acknowledge_alert_sets_fields(factory):
    from bawan.portfolio.data import acknowledge_alert, upsert_risk_alerts, PF_RISK_ALERTS
    from sqlalchemy import select
    with factory() as session:
        pid = _create_portfolio(session)
        upsert_risk_alerts(session, pid, [_alert()], date(2026, 12, 23))
        row_id = session.execute(select(PF_RISK_ALERTS.id)).scalar_one()
        rec = acknowledge_alert(session, row_id, "reviewer")
        session.commit()
        assert rec is not None
        assert rec.acknowledged_by == "reviewer"
        assert rec.acknowledged_at is not None
        # 不存在的 id → None
        import uuid as _uuid
        assert acknowledge_alert(session, _uuid.uuid4(), "x") is None
```

注意:`_create_portfolio(session)` 是測試內小 helper(若 test_data.py 已有建 portfolio 的 helper 就沿用;沒有的話加一個:`def _create_portfolio(session): from bawan.portfolio.data import get_or_create_portfolio; return get_or_create_portfolio(session, "default", "test")`)。

- [ ] **Step 2: 跑測試確認失敗**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_data.py -q -k "snapshot or alert"`
Expected: ImportError(函數不存在)。

- [ ] **Step 3: 實作 helper**

在 `bawan/portfolio/data.py` 檔尾加。需要 import:`from datetime import UTC, date, datetime, timedelta`、`from bawan.portfolio.types import RiskAlert, RiskAlertRecord, RiskDashboard`、`case, func` 從 sqlalchemy(ack 重置用 CASE)。

```python
def insert_risk_snapshot(session: Session, portfolio_id: uuid.UUID, snapshot: RiskDashboard) -> uuid.UUID:
    snapshot_id = uuid.uuid4()
    now = datetime.now(UTC)
    session.execute(
        insert(PF_RISK_SNAPSHOTS).values(
            id=snapshot_id,
            portfolio_id=portfolio_id,
            captured_at=now,
            total_value=snapshot.total_value,
            max_sector_pct=snapshot.max_sector_pct,
            portfolio_var_95=snapshot.portfolio_var_95,
            portfolio_var_99=snapshot.portfolio_var_99,
            total_pnl=snapshot.total_pnl,
            position_count=snapshot.position_count,
            sector_concentration=snapshot.sector_concentration,
        )
    )
    return snapshot_id


def upsert_risk_alerts(
    session: Session,
    portfolio_id: uuid.UUID,
    alerts: list[RiskAlert],
    alert_date: date,
) -> tuple[int, int]:
    """Returns (upserted, deduped) counts. Ack is reset only on warning→critical."""
    now = datetime.now(UTC)
    upserted = 0
    deduped = 0
    for alert in alerts:
        target_key = _extract_target_key(alert.details)[:100]
        existing = session.execute(
            select(PF_RISK_ALERTS).where(
                PF_RISK_ALERTS.c.portfolio_id == portfolio_id,
                PF_RISK_ALERTS.c.alert_type == alert.alert_type,
                PF_RISK_ALERTS.c.target_key == target_key,
                PF_RISK_ALERTS.c.alert_date == alert_date,
            )
        ).mappings().one_or_none()
        if existing is None:
            session.execute(
                insert(PF_RISK_ALERTS).values(
                    id=uuid.uuid4(),
                    portfolio_id=portfolio_id,
                    alert_type=alert.alert_type,
                    target_key=target_key,
                    alert_date=alert_date,
                    severity=alert.severity,
                    message=alert.message,
                    details=alert.details,
                    created_at=now,
                    updated_at=now,
                )
            )
            upserted += 1
        else:
            ack_reset = (
                existing["acknowledged_at"] is not None
                and existing["severity"] == "warning"
                and alert.severity == "critical"
            )
            values = dict(
                severity=alert.severity,
                message=alert.message,
                details=alert.details,
                updated_at=now,
            )
            if ack_reset:
                values["acknowledged_at"] = None
                values["acknowledged_by"] = None
            session.execute(
                update(PF_RISK_ALERTS)
                .where(PF_RISK_ALERTS.c.id == existing["id"])
                .values(**values)
            )
            deduped += 1
    return upserted, deduped


def _row_to_alert_record(row) -> RiskAlertRecord:
    return RiskAlertRecord(
        id=str(row["id"]),
        portfolio_id=str(row["portfolio_id"]),
        alert_type=row["alert_type"],
        target_key=row["target_key"],
        alert_date=row["alert_date"].isoformat(),
        severity=row["severity"],
        message=row["message"],
        details=row["details"],
        created_at=row["created_at"].isoformat(),
        updated_at=row["updated_at"].isoformat(),
        acknowledged_at=row["acknowledged_at"].isoformat() if row["acknowledged_at"] else None,
        acknowledged_by=row["acknowledged_by"],
    )


def list_alert_history(
    session: Session,
    portfolio_id: uuid.UUID,
    alert_type: str | None = None,
    severity: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    unacked_only: bool = False,
    limit: int = 50,
) -> list[RiskAlertRecord]:
    stmt = select(PF_RISK_ALERTS).where(PF_RISK_ALERTS.c.portfolio_id == portfolio_id)
    if alert_type is not None:
        stmt = stmt.where(PF_RISK_ALERTS.c.alert_type == alert_type)
    if severity is not None:
        stmt = stmt.where(PF_RISK_ALERTS.c.severity == severity)
    if date_from is not None:
        stmt = stmt.where(PF_RISK_ALERTS.c.alert_date >= date_from)
    if date_to is not None:
        stmt = stmt.where(PF_RISK_ALERTS.c.alert_date <= date_to)
    if unacked_only:
        stmt = stmt.where(PF_RISK_ALERTS.c.acknowledged_at.is_(None))
    stmt = stmt.order_by(PF_RISK_ALERTS.c.alert_date.desc()).limit(limit)
    return [_row_to_alert_record(row) for row in session.execute(stmt).mappings().all()]


def acknowledge_alert(session: Session, alert_id: uuid.UUID, acknowledged_by: str) -> RiskAlertRecord | None:
    now = datetime.now(UTC)
    result = session.execute(
        update(PF_RISK_ALERTS)
        .where(PF_RISK_ALERTS.c.id == alert_id)
        .values(acknowledged_at=now, acknowledged_by=acknowledged_by, updated_at=now)
    )
    if result.rowcount == 0:
        return None
    row = session.execute(
        select(PF_RISK_ALERTS).where(PF_RISK_ALERTS.c.id == alert_id)
    ).mappings().one()
    return _row_to_alert_record(row)
```

注意:`Session` type 已在 data.py import(:57)。`update`/`select`/`insert` 已 import(:37-53)。datetime/date/UTC import 需確認(data.py 頂部若無 `from datetime import ...` 則加)。ack 重置在 Python 端判斷 escalation 條件后用一般 update+values(不需要 SQL CASE)。

`_extract_target_key` 的定義與測試見 Task 4(放 data.py 模組級私有函數,避免 data→service 反向 import 違反 layers 契約)。

---

