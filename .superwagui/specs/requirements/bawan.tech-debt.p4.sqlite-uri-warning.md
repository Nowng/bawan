---
id: bawan.tech-debt.p4.sqlite-uri-warning
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: SQLite URI SAWarning 消除
sources:
  - path: bawan/platform/db.py
    startLine: 171
    endLine: 192
    digest: sha256:5992c80d088687730e0239aaa38e8e7f90871d35e15543e4c646c37365338396
    certainty: static
  - path: bawan/platform/db.py
    startLine: 239
    endLine: 282
    digest: sha256:c8cde4279728caf2d6f867bc0c4b63fd50beb24e23c9658a73839b6cba16c472
    certainty: static
  - path: bawan/platform/db.py
    startLine: 285
    endLine: 327
    digest: sha256:d0fb55d9dad67ad179dc30b6644d23447b1c75c11d04ac4ad6f7b923d13ba6c6
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P4-2）
  - at: 2026-12-30
    by: agent
    action: edit
    note: T13 解析：runtime 路徑查驗乾淨（bawan/platform/config.py:60 預設 sqlite:///bawan.db、無
      .env、production code 無帶 URI-only 參數 URL）；SAWarning
      唯一觸發源＝tests/unit/test_db_memory.py::test_memory_pool_selection 刻意傳
      sqlite:///ordinary.db?mode=memory（無 uri=true）驗證參數被忽略、不歸類 memory
      的語意；修法＝該測試加針對性 pytest.mark.filterwarnings（ignore:Query string
      argument:sqlalchemy.exc.SAWarning）；守衛未動（warn-not-raise 保留）；db.py citations
      不受影響。
  - at: 2026-12-31
    by: Nowng
    action: transition
    note: T1–T16 實作完成、結果與設計一致；Nowng 裁示轉入審查隊列
  - at: 2026-12-31
    by: Nowng
    action: transition
    note: 全量驗證綠（pytest 3727 passed、lint-imports 13 KEPT、ruff clean、mypy 0
      errors、citations 808/808、drift 0）；Nowng 裁示 confirm 2026-12-31
---

WHEN platform db 模組建立 SQLite 連線（bawan/platform/db.py:248,293），THE SYSTEM SHALL NOT 触发 SAWarning——`_warn_sqlite_uri_params` 守衛（db.py:171，warn-not-raise 是 2026-12-23 刻意設計、不可改 raise）不再 fired：找出 runtime URL 何處帶 mode/cache 等 URI-only 參數而無 `uri=true`（config/.env/預設值），補 `uri=true` 或清參數。