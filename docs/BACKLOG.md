# BACKLOG — 待查驗項目

> 2027-01-01 integration live round（`uv run pytest -m integration tests/integration`）結果：
> **2 failed, 198 passed, 22 skipped, 3982 deselected, 1 xfailed, 1 warning**（156.72s，exit 1）。
> 兩項 Failed 列為待查驗；非 code regression 的初步判讀如下，仍需後續確認。

## 1. TAIFEX `futDataDown` 403（待查驗：上游 bot 阻擋 vs 請求參數漂移）

- **失敗測試**：`tests/integration/test_taifex.py::TestFuturesDailyGateway::test_fixed_days_parse`
- **錯誤**：`POST https://www.taifex.com.tw/cht/3/futDataDown` → `403 Client Error: Forbidden`
- **呼叫鏈**：`tests/integration/test_taifex.py:153` → `bawan/sources/taifex/daily_report.py:76`（`futures_quotes`）→ `bawan/sources/taifex/download.py:31`（`download_table`）
- **伴隨 log**：`bawan/platform/circuit_breaker.py:158`「Circuit for taifex.com.tw open for 30s: HTTP 403」；`bawan/platform/api_client.py:385`「Failed to fetch bytes ... 403 Client Error: Forbidden」
- **初步判讀**：端點層 bot 阻擋（非 code regression）；README 故障排除表既有記載「期交所偶發 403，約數十分鐘冷卻」
- **待查驗**：
  - (a) 隔時重跑，確認是否為暫時性阻擋；
  - (b) 若持續 403：比對上游下載頁的請求參數／Headers 是否漂移（UA、Referer、表單欄位）；
  - (c) 評估 integration 斷言調整（retry／backoff，或標記為非阻塞）。

## 2. MOPS 法說會 `pub` 市場空資料（待查驗：資料可用性 vs 頁面結構漂移）

- **失敗測試**：`tests/integration/test_mops.py::TestInvestorConferenceGateway::test_other_markets_parse[pub]`（`tests/integration/test_mops.py:127` AssertionError）
- **現象**：MOPS 投資人會議（法說會）「pub（公開發行）」市場回傳空 rows（民國 114 年 7 月／2025-07）；測試假設該月應有資料；`otc`、`rotc` 變體通過
- **初步判讀**：資料可用性問題（該月無 pub 法說會資料，或網站已下架該筆）或頁面結構變更
- **待查驗**：
  - (a) 手動開 MOPS 法說會頁面，確認 2025-07 `pub` 是否確有資料；
  - (b) 若確定無資料 → 測試改為「允許空結果但結構正確」或改用確有資料的月份；
  - (c) 若頁面結構變更 → 更新 parser 與契約測試。

## 3. 機關名稱「關稅署」應為「關務署」（待辦：批次修正＋spec 引用 re-anchor）

- **發現脈絡**：2027-01-01 README 專案簡介改寫輪，查證總經資料來源機關名稱時發現：正式名稱為「財政部關務署」——民國 102 年（2013）元旦由「財政部關稅總局」組織改造更名（來源：web.customs.gov.tw 業務介紹／海關大事紀；data.gov.tw dataset 6053「海關進出口貿易統計」提供機關＝財政部關務署）。「財政部關稅署」並非存在机关，屬上游（twei）延誤的命名錯誤。
- **已修正（本輪）**：README.md 專案簡介段落、§4 macro 分類列（L72）、§4 資料來源表 `customs` 列（L242）——關稅署→關務署；README 引用已 re-anchor（docs-merge.md：README 1-320，digest sha256:23651ddd…）。
- **未修正（被 spec 引用，不能直接改）**：
  - `bawan/platform/registry.py:50,53`（15 支 spec 引用）
  - `bawan/macro/tools.py:311`（20 支 spec 引用）
  - `bawan/macro/parsers/customs.py:1`（2 支 spec 引用）
  - `bawan/macro/__init__.py:4`（0 支引用，可直接改）
  - `skills/bawan/SKILL.md:2277`（docs-merge 引用 6-2328）
  - `skills/bawan-macro-analysis/SKILL.md:14`（docs-merge 引用 6-219、signal-governance-constraint 引用）
- **待辦**：批次修正時需对下列檔案的 spec 引用重新錨定（重算各引用範圍 digest），再跑 `spwg verify` 確認 citations 全數通過與 drift 0。

## 4. brokerflow 2 支工具未列入 SKILL.md 型錄（待查驗：文件缺口 vs 設計排除）

- **發現脈絡**：2027-01-01 實機測試前盤點（launcher extras 修復）時發現：`bawan/brokerflow/tools.py:114` 的 `register_tools` 會註冊 `get_broker_branch_ranking` 與 `get_broker_branch_summary`（券商分點流向，依赖 brokerflow extra：ddddocr OCR＋beautifulsoup4），但 `skills/bawan/SKILL.md` 的 278 支型錄完全沒有這兩支——文件宣稱的「278 read-only tools」与程式可注册面存在落差。
- **現行處置（本輪決定）**：launcher 的 extras 清单刻意不含 brokerflow（OCR 依赖沉重；且不在型錄）→ 預設安裝曝光面＝型錄 278＋資源工具 1，与文件精确對齊。
- **待辦**：確認設計意图——(a) 若這兩支属於型錄：補進 SKILL.md 型錄＋launcher extras；(b) 若属 opt-in 領域：在 README/SKILL.md 說明 brokerflow extra 的启用方式，並考慮在缺席警告文案中指引。

## 附註（非阻塞觀察）

- `tests/integration/test_taifex.py::TestOpenApiServesJson::test_openapi_still_serves_json_for_some_endpoint` 出現 urllib3 `InsecureRequestWarning`（對本機測試 server 的未驗證 HTTPS 連線；測試本身通過）。低優先：可評估測試端關閉該 warning 或改用 http。
