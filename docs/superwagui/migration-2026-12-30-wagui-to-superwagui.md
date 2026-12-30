# Migration Record: wagui → superwagui（maintenance）

日期：2026-12-30。性質：**maintenance**（非功能開發；D7 裁示記錄為 maintenance，不走 pipeline 推進）。

## 背景

spec store 與文件路徑自舊版 wagui 慣例（`.wagui/stores/bawan/`、`docs/superpowers/`、`.superpowers/sdd/`）
遷移至 superwagui 規範路徑（`.superwagui/`、`docs/superwagui/`）。引用基準由「stock/ 上層目錄為根
（帶 `bawan-mcp/` 字首）」改為「repo 根目錄為根」。

## 裁示（D1–D7）

| # | 裁示 | 結論 |
|---|------|------|
| D1 | 引用基準 | 准——以 repo 根目錄為根，不再帶 `bawan-mcp/` 字首 |
| D2 | store 版本取捨 | (a)——依 local/github 檔案時間與內容判斷，以時間較新版本為準 |
| D3 | spec 入庫路徑 | (a)——`.superwagui/specs/` 入庫版控 |
| D4 | sdd 歸檔 | (a)——原樣歸檔至 `docs/superwagui/ledger/`（不改寫歷史路徑引用） |
| D5 | .gitignore | 沿襲忽略慣例（specs 入庫、衍生性 facts 忽略），調整到 superwagui 規範路徑 |
| D6 | 歷史 branch | 壓進歷史 branch |
| D7 | 記錄性質 | 記錄為 maintenance |

## 搬遷對照

| 舊路徑 | 新路徑 | 備註 |
|--------|--------|------|
| `.wagui/stores/bawan/specs/`（791 檔：556 requirement＋6 design-decision＋229 impl-note＋`_meta/events.jsonl`） | `.superwagui/specs/` | git mv 保留 history；引用全部 re-anchor 至 repo-root 相對路徑 |
| `.wagui/stores/bawan/facts/`（facts.json、.scan-cache.json、facts-20261215.bak.json） | —（刪除） | 衍生性資料，不入庫；以 superwagui scan 重新生成 |
| `docs/superpowers/plans/`（5 檔） | `docs/superwagui/plans/` | git mv |
| `docs/superpowers/specs/`（3 檔） | `docs/superwagui/specs/` | git mv |
| `.superpowers/sdd/`（4 個 sdd run 目錄） | `docs/superwagui/ledger/` | D4 原樣歸檔；`sdd/.gitignore`（內容 `*`）留原地不搬，避免 ignore 整個 ledger |
| `.superpowers/todo-p2-closeout.md` | —（留原地） | active TODO，非迁移范围 |

## Facts 重建

以 superwagui `scanRepo` 重新生成 `.superwagui/facts.json`：

- 667 files／7180 facts／byLanguage `{python: 7180}`，耗時 ~1.2s
- `excludeDirs: ['.venv']`——排除虛擬環境（舊 scan 有 5 條 `.venv` 引用落入 spec digest 錨點，本次一併排除）
- 引用 `file` 欄位為 repo-root 相對（如 `bawan/analyst/__init__.py`），符合 D1
- `.superwagui/facts.json` 與 `.superwagui/.scan-cache.json` 加入 `.gitignore`（D5）

## Living docs 更新

路徑引用更新（歷史文件不改寫）：

- `README.md`（spec store 路徑與引用基準敘述）
- `docs/README.md`（目錄樹、store 使用段、注意事項）
- `docs/FEATURE-MAP.md` 與 `docs/design/FEATURE-MAP.md`（兩者為同步副本，一併更新）
- `bawan/derivatives/options/payoff.py`、`bawan/technical/patterns.py`（docstring 路徑）
- `tests/analyst/test_client.py`（docstring 路徑）
- `bawan/p4-impl-map.md`、`bawan/p4-porting-contract.md`（store 路徑）
- `.gitignore`（D5）

## 明確不改寫（歷史記錄）

`docs/design/2026-12-*`（plan/ledger/design）、`docs/bawan-docs/*`、`docs/design/FEATURE-MAP.md` 以外的
历史快照引用、`.superwagui/specs/impl/bawan.technical.port-audit.md` 的歷史 audit 註記、
`docs/scripts/build-drafts.py`（one-off 歷史腳本，讀 stock/ 層 sibling stores）、
`docs/superwagui/ledger/` 內 sdd 執行記錄、`docs/superwagui/plans/` 與 `specs/` 內文。

## 排除項

- `image/`（icon 資源，未追蹤）——不入本次 commit
- `README.md` 用戶 icon 改动（`image/icon.png` 引用行）——commit 後回填工作區，保持未 commit 狀態

## 驗證

見 commit 前之 `spwg verify`／pytest 結果（記錄於 commit message 與本次 maintenance 回報）。