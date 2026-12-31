---
id: bawan.tech-debt.p4.vectorbt-warning-policy
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: vectorbt Pandas4Warning 處理
sources:
  - path: pyproject.toml
    startLine: 41
    endLine: 41
    digest: sha256:f212330cf9ded7006df40892f5b3fa749044a10e8b0ce3959cc70630dedc6a3d
    certainty: static
  - path: pyproject.toml
    startLine: 77
    endLine: 77
    digest: sha256:4ac5dd2673a95cca51070b5ffb952d9535e8011695659cb25aaf8f2d42b6bb3c
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P4-3）
  - at: 2026-12-30
    by: agent
    action: edit
    note: T14 解析：上游查證（delegate 2026-12-30）——vectorbt 最新 1.2.3（2026-12-24 _release）與
      master 同行未修（vectorbt/records/base.py:614 `df.rename(columns=new_columns,
      inplace=True)`）；GitHub 0 issues/PRs 追蹤 Pandas4Warning/inplace 弃用→upgrade
      無效。採文件化 suppression：pyproject.toml [tool.pytest.ini_options] 加
      filterwarnings（ignore:The inplace keyword in DataFrame.rename is
      deprecated:pandas.errors.Pandas4Warning）。觸發路徑：bawan/backtest/engine.py:241,286,426→portfolio.trades.records_readable；~1960
      warnings 全源此單行（5 測試檔）。實證：tests/backtest+tests/technical 482 passed 0
      warnings；本 repo test_engine.py 21 passed 無警告段。未改上游原始碼、無
      monkey-patch、vectorbt>=1.1.0 pin 維持（upgrade 為獨立決策）。
  - at: 2026-12-31
    by: Nowng
    action: transition
    note: T1–T16 實作完成、結果與設計一致；Nowng 裁示轉入審查隊列
  - at: 2026-12-31
    by: Nowng
    action: transition
    note: 全量驗證綠（pytest 3727 passed、lint-imports 13 KEPT、ruff clean、mypy 0
      errors、citations 808/808、drift 0）；Nowng 裁示 confirm 2026-12-31
  - at: 2026-12-31
    by: agent
    action: edit
    note: Citation 重錨（longrange-price-yfinance 分支）：yfinance 升主依賴（+3 行）與 market_data extra 移除（−1 行）令 pyproject.toml 行號位移，[38,38]→[41,41]、[75,75]→[77,77]；內容未變、digest 同。
---

測試套件 Pandas4Warning 總數（現 ~1960/1969，上游 vectorbt 1.2.2 × pandas 3.1.2 的 `inplace` 弃用）shall 清零或文件化：先查上游修復版（upgrade vectorbt）；無解則 pytest `filterwarnings` 文件化 suppression（理由：上游未修、非我方代码、pinned extra）；不改上游原始碼、不 monkey-patch。