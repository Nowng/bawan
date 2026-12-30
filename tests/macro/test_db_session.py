"""T10（bawan.tech-debt.p3.macro-db-session）：共享 db_session() context manager 契約。

消除 tools.py 15× connect/close boilerplate 的共用 session helper：
- with 塊內 yield 可用連線（schema 已建、Row factory 生效）
- 正常與例外退出都必須关闭連線
"""
import sqlite3

import pytest

from bawan.macro.db import db_session, upsert_indicator


def test_db_session_yields_working_connection(tmp_path):
    with db_session(tmp_path / "sess.db") as conn:
        upsert_indicator(conn, "cbc", "EF03M01", "準備貨幣", unit="億元")
        row = conn.execute("SELECT COUNT(*) AS n FROM indicator").fetchone()
        assert row["n"] == 1


def test_db_session_closes_on_normal_exit(tmp_path):
    with db_session(tmp_path / "sess.db") as conn:
        pass
    with pytest.raises(sqlite3.ProgrammingError):
        conn.execute("SELECT 1")


def test_db_session_closes_on_exception(tmp_path):
    held = None
    with pytest.raises(RuntimeError):
        with db_session(tmp_path / "sess.db") as conn:
            held = conn
            raise RuntimeError("boom")
    with pytest.raises(sqlite3.ProgrammingError):
        held.execute("SELECT 1")
