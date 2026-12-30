> **From the plan header.** Its Global Constraints bind this task. The
> rest is context for the whole plan, not work for this task: your
> requirements are the Task 2 section after the line of dashes.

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

### Task 2: data.py 兩張新表

**Files:**
- Modify: `bawan/portfolio/data.py`(import 區 + PF_POSITIONS 之後)
- Test: `tests/portfolio/test_data.py`

- [ ] **Step 1: 寫失敗測試**

在 `tests/portfolio/test_data.py` 加:

```python
from bawan.portfolio.data import PF_RISK_ALERTS, PF_RISK_SNAPSHOTS
from sqlalchemy import inspect


def test_risk_tables_registered(factory):
    inspector = inspect(factory.kw["bind"])
    tables = set(inspector.get_table_names())
    assert "pf_risk_snapshots" in tables
    assert "pf_risk_alerts" in tables


def test_pf_risk_alerts_unique_constraint(factory):
    inspector = inspect(factory.kw["bind"])
    uniques = {
        tuple(col["column_name"] for col in u["columns"])
        for u in inspector.get_unique_constraints("pf_risk_alerts")
    }
    assert ("portfolio_id", "alert_type", "target_key", "alert_date") in uniques


def test_pf_risk_snapshots_columns(factory):
    inspector = inspect(factory.kw["bind"])
    cols = {c["name"] for c in inspector.get_columns("pf_risk_snapshots")}
    expected = {
        "id", "portfolio_id", "captured_at", "total_value", "max_sector_pct",
        "portfolio_var_95", "portfolio_var_99", "total_pnl", "position_count",
        "sector_concentration",
    }
    assert expected == cols
```

注意:factory fixture 回傳 sessionmaker,`factory.kw["bind"]` 拿 engine;若現有 fixture 未暴露此型別,改用測試內自建 engine(参考 test_data.py 頂部現有 pattern)。

- [ ] **Step 2: 跑測試確認失敗**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_data.py -q -k risk`
Expected: ImportError(PF_RISK_SNAPSHOTS 不存在)。

- [ ] **Step 3: 實作表定義**

`bawan/portfolio/data.py`:

1. import 區(:37-53)加 `Date`, `Integer`, `JSON` 到 sqlalchemy import 列。
2. PF_POSITIONS 之後加:

```python
PF_RISK_SNAPSHOTS = Table(
    "pf_risk_snapshots",
    METADATA,
    Column("id", Uuid, primary_key=True, default=uuid.uuid4),
    Column("portfolio_id", Uuid, ForeignKey("pf_portfolios.id", ondelete="CASCADE"), nullable=False, index=True),
    Column("captured_at", DateTime(timezone=True), nullable=False, index=True),
    Column("total_value", Numeric(20, 4), nullable=False),
    Column("max_sector_pct", Numeric(8, 4), nullable=False),
    Column("portfolio_var_95", Numeric(20, 4), nullable=False),
    Column("portfolio_var_99", Numeric(20, 4), nullable=False),
    Column("total_pnl", Numeric(20, 4), nullable=False),
    Column("position_count", Integer, nullable=False),
    Column("sector_concentration", JSON, nullable=False),
)

PF_RISK_ALERTS = Table(
    "pf_risk_alerts",
    METADATA,
    Column("id", Uuid, primary_key=True, default=uuid.uuid4),
    Column("portfolio_id", Uuid, ForeignKey("pf_portfolios.id", ondelete="CASCADE"), nullable=False, index=True),
    Column("alert_type", String(50), nullable=False),
    Column("target_key", String(100), nullable=False, server_default="portfolio"),
    Column("alert_date", Date, nullable=False),
    Column("severity", String(20), nullable=False),
    Column("message", Text, nullable=False),
    Column("details", JSON, nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("updated_at", DateTime(timezone=True), nullable=False),
    Column("acknowledged_at", DateTime(timezone=True), nullable=True),
    Column("acknowledged_by", String(100), nullable=True),
    UniqueConstraint(
        "portfolio_id", "alert_type", "target_key", "alert_date",
        name="uq_pf_risk_alerts_daily",
    ),
)
```

注意:確認 data.py 既有 import 已有 `uuid` 模組(PF_PORTFOLIOS default=uuid.uuid4 在用);若無,加 `import uuid`。`Date`/`Integer`/`JSON` 從 sqlalchemy import。

- [ ] **Step 4: 跑測試確認通過**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_data.py -q -k risk`
Expected: PASS。

- [ ] **Step 5: Commit**

```bash
git add bawan/portfolio/data.py tests/portfolio/test_data.py
git commit -m "feat(portfolio): add pf_risk_snapshots and pf_risk_alerts tables"
```

---
