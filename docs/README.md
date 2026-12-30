# bawan-mcp 檔案結構說明

本目錄包含 bawan-mcp 專案的所有檔案和規格。

## 目錄結構

```
bawan-mcp/
├── .superwagui/
│   ├── specs/                  # superwagui spec store (791 個 spec 檔案)
│   │   ├── requirements/       # 需求規格
│   │   ├── design/             # 設計決策
│   │   ├── impl/               # 實作筆記
│   │   ├── tests/              # 測試案例
│   │   └── _meta/              # 元資料
│   ├── facts.json              # 衍生性事實資料庫（gitignore，不入庫）
│   └── .scan-cache.json        # 掃描快取（gitignore）
├── docs/
│   ├── design/                  # 設計檔案和計劃 (30+ 個 markdown 檔案)
│   │   ├── 2026-12-*-bawan-*-plan.md
│   │   ├── 2026-12-*-bawan-*-design.md
│   │   └── 2026-12-*-bawan-*-ledger.md
│   ├── FEATURE-MAP.md           # 功能對照表
│   ├── authored/                # 規格撰寫草稿 (JSON)
│   ├── bawan-docs/              # 原始檔案
│   │   ├── contracts/           # API 契約
│   │   ├── execution-ledger.md
│   │   ├── node-inventory.md
│   │   └── verification-report.md
│   ├── dossier/                 # 規格檔案彙整
│   ├── scripts/                 # 規格處理指令碼
│   └── superwagui/              # superwagui 計劃／設計／執行記錄
│       ├── plans/               # 開發計劃（原 docs/superpowers/plans/）
│       ├── specs/               # 設計文件（原 docs/superpowers/specs/）
│       └── ledger/              # sdd 執行記錄（原 .superpowers/sdd/）
└── bawan/                       # Python 套件原始碼
```

## superwagui Store 使用

superwagui spec store 位於 `.superwagui/`，包含 791 個已確認的規格節點（556 requirement＋6 design-decision＋229 impl-note）。

### 使用 superwagui CLI（spwg）

```bash
# 管線狀態／驗證
cd /mnt/md0/raid0_home/sensei/works/stock/bawan-mcp
node /mnt/md0/raid0_home/sensei/.pi/agent/git/github.com/Nowng/superwagui/bin/spwg.mjs status
node /mnt/md0/raid0_home/sensei/.pi/agent/git/github.com/Nowng/superwagui/bin/spwg.mjs verify --test-cmd "uv run pytest"
```

### 規格統計

- **總計**: 791 個 spec 檔案
- **狀態**: 全部 `confirmed`
- **來源**: 從 twsemcp 和 maverick spec stores 衍生

## 設計檔案

`docs/design/` 目錄包含所有設計檔案和開發日誌：

- **plan**: 開發計劃 (`*-plan.md`)
- **design**: 設計檔案 (`*-design.md`)
- **ledger**: 開發日誌 (`*-ledger.md`)
- **verification-report**: 驗證報告 (`*-verification-report.md`)

## 注意事項

1. **路徑引用**: `docs/superwagui/` 由原 `docs/superpowers/` 與 `.superpowers/sdd/` 遷入；歷史文件（`docs/design/`、`docs/bawan-docs/` 等）內的路徑引用維持原樣不改寫
2. **Spec 引用**: spec 節點的引用路徑以 repo 根目錄為根（如 `bawan/...`、`tests/...`、`docs/...`），不再帶 `bawan-mcp/` 字首
3. **Git 管理**: spec store `.superwagui/specs/`（規格節點＋audit log）已入庫版控；衍生性 facts（`.superwagui/facts.json`、`.superwagui/.scan-cache.json`）加入 `.gitignore`
