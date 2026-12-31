# 券商分點買賣日報表整合設計（broker-branch-flow）

日期：2026-12-31
狀態：待用戶核准（CLARIFYING 產出）
作者：agent（brainstorming skill 流程）
修訂：r1（2026-12-31）——builder check 回饋已 fold：Q1 預設日期規則裁定（歸屬日+按需抓取）；Q2 邊界行為以 9999 實測＋官方頁面 facts 解決（回應分類状态機、NO_DATA 语义、上市-only 范疇、cutoff 16:00）

## 1. _intent 與為什麼_

bawan 系統目前缺少「券商分點買賣日報表」維度：無法回答「某檔股票今天哪些分點在買、買多少」「近 N 日哪些分點持續 accumulation」。既有 `get_broker_branch_info`（`bawan/market_data/market/broker.py:56`，OpenData `/opendata/OpenData_BRK02`）只是分點目錄（地址/負責人），**無重疊**。

資料來源：證交所「券商分點資訊揭露網」BSR（`https://bsr.twse.com.tw/bshtm/bsMenu.aspx`）。用戶指定參考 repo `xingting1026/stockautofetch` 的 `fetch.py`（selenium 路線）；本專案探測已證明**純 requests 路線可行**（機器無 chromedriver，selenium 路線不可用）。

## 2. Goals / Non-goals / Anti-goals

### Goals
- G1：抓取指定股票**最新一營業日**的券商分點成交價量（一般交易模式）并解析為結構化資料。
- G2：本地 store 逐日累積（trade_date × stock × branch × 價格級 × 買/賣股數），冪等 upsert。
- G3：工具 `get_broker_branch_ranking`——單日分點排行（買進/賣出/淨額排序，top N）。
- G4：工具 `get_broker_branch_summary`——近 N 日分點累計彙總，**誠實回報覆蓋範圍**（哪些日期有資料、起訖日、冷啟動說明）。
- G5：依赖 isolation 於 optional extra `[brokerflow]`；extra 缺席時零工具註冊＋一條清晰 warning（沿襲 scheduler availability contract，never raise at registration）。

### Non-goals（v1）
- 鉅額交易模式（CSV 結構已探測：全市場報表、多「交易種類」欄、股票代號過濾無效须本地過濾→列 v2）。
- 排程每日預抓 watchlist（用戶裁示 (a)；未来若手動累積麻煩可加 (b)，不動 v1 架構）。
- 歷史回補——**資料來源硬限制**：BSR 查詢表單無日期欄、僅回傳最新一營業日，歷史只能自首次使用日起累積。
- 跨股比較、分點檔案頁、法人/foreign 合計分析。
- 上櫃（TPEx）股票——BSR 僅提供集中市場（上市）資料；上櫃由櫃買中心另一獨立系統（tpex.org.tw「券商買賣證券日報表查詢系統」）提供，屬另一套 client，列 v2。
- 6 位數 ETF/權證代號——BSR 是否接受未實測，v1 僅 4 碼代號。

### Anti-goals（做了就是失敗）
- 對政府站濫發請求（無快取重抓、無節制 retry）。
- 掩蓋覆蓋範圍：把「只有 3 天歷史」報成「近 N 日完整分析」。
- extra 缺席時 import 即炸（必须零工具＋warning）。

## 3. 用戶裁示（記錄）

- 立項：**准**（m05083「1. 准」）。
- 依赖：**optional extra**（m05083「2. optional extra」）。
- 工具範圍：**「單日分點排行」和「近 N 日累積＋彙總分析」都做**（m05083「3. …都做」）。
- 歷史累積策略：**(a) 按需抓取＋當日快取**（m05124「(a)」；(b) 排程預抓被否——冷啟動同樣存在、多绑 [scheduler] extra、對政府站請求量更大）。

## 4. Constraints（探測實證，2026-12-30/31）

- C1：BSR 為 ASP.NET WebForms＋驗證碼（5 字元英數）；查詢表單無日期參數；僅回傳最新一營業日資料。
- C2：**每次 attempt 必須全新 session**——舊 cookie/舊驗證碼會 silent fail（實測：13314B 回應、無下載連結、無錯誤字樣）。
- C3：CSV＝**UTF-8 with BOM**（server `Content-Type: text/csv; charset=utf-8`；stockautofetch 的 big5 假設在此失效）。一般交易模式結構（實證 `/tmp/bsr_2330_normal.csv`，319,422B/3392 行/817 unique 分點）：
  - 行1 標題「券商買賣股票成交價量資訊」；行2 `股票代碼,="2330"`；行3 header。
  - header＝`序號,券商,價格,買進股數,賣出股數,,序號,券商,價格,買進股數,賣出股數`——**左右兩組平行欄**（奇偶序號交錯排列，欄6 為空分隔）。
  - 資料行全 quoted；**序號是 row counter 非分點排名**；每分點每價格級（5 元Tick ladder：2130/2135/2140…）多列；**無日期欄**。
  - 券商欄＝**代碼前綴＋名稱**：`"1020合　　庫"` → code `1020`、name `合　　庫`（全角空格 U+3000 padding）；`"9800 元大"` → code `9800`、name `元大`。
  - 價格形如 `"2130.00"`（2 位小數）、股數整數。
- C4：政府站禮貌：同股同日 ≤1 請求（當日快取）；retry 間隔 ≥1s；預設 requests UA 實測可用（无需伪装）。
- C5：ddddocr 辨識非 100%（實測探測 2/2 首试即中，但設計必須假設 miss 并重試）。
- C6：repo 慣例：`@handle_api_errors` ToolError 契約（`bawan/platform/decorators.py`）、optional extra availability contract（`bawan/scheduler/tools.py:120-143` pattern）、importlinter domain 分層、中文 conventional commits、TDD。
- C7：交易日判定 reuse `bawan/market_data/trading_calendar.py`（`TWSETradingCalendar:95`、`_trading_days:79`；API 失败 loudly raise，無 silent fallback）。
- C8：探測 artifacts 在 /tmp（ephemeral）：`/tmp/probe_bsr_stage3.py`（self-contained 抓取脚本，表單欄位权威参考）、`/tmp/bsr_2330_normal.csv`、`/tmp/bsr_2330_excd.csv`、OCR 環境 `/tmp/ocr-venv`（uv＋py3.13：ddddocr 1.6.1/onnxruntime 1.32.0/opencv-python-headless 5.1.0.95，417MB）。若被清：結構已固化於本文件，重探測即可；實作階段需重建 OCR 環境（uv 安裝 ~2 分鐘）。（2026-12-31 複核：ocr-venv 仍可用、ddddocr import OK。）
- C9（實測 2026-12-31，代號 9999）：无效/無資料代號 → POST 200（~17.9KB），頁面含 `<span id="Label_ErrorMsg">查無資料</span>`、無 `HyperLink_DownloadCSV`、表單重繪（6 tables）。**「查無資料」無法區分「代號不存在」vs「該日無分點成交（停止交易/零成交）」vs「資料尚未發布」**——三者同一回應形态。
- C10（官方頁面 facts）：BSR「僅提供集中市場當日交易資料」；一般/零股交易報表產製時間＝每交易日 **15:00–16:00**、鉅額交易 17:00–18:00；自 103/12/1 起每檔查詢前均須驗證碼；僅支援 HTTPS。券商資訊＝自營部門＋經紀受託合計。
- C11（OCR 實測）：驗證码 miss 真实存在（9999 探測 2 attempts 中 1 次 OCR 回 4 字元）——retry 是必要設計而非例外路徑。
- C12（范疇）：上櫃股票資料在 TPEx 獨立系統（非 BSR）；v1 範圍＝上市 4 碼代號。

## 5. Approaches（考慮過的方法）

| 方案 | 內容 | 取捨 | 結論 |
|---|---|---|---|
| A1 按需抓取＋當日快取 | 工具呼叫時抓當日入 store（同股同日用快取），N 日分析讀 store | 零新機制、實作最小；冷啟動（history 自首次使用起） | **用戶選 (a)** |
| A2 排程每日預抓 watchlist | 內建排程自動抓关注清單 | 需 watchlist 設定＋內建 job、绑 [scheduler] extra；冷啟動同樣存在；政府站請求量更大 | 否決 |
| A3 混合 | A1 打底、A2 列未来扩展 | 本质＝「先做 A1」，無額外價值 | 否決 |

抓取層技術路線：**純 requests**（探測驗證）vs selenium（stockautofetch 原做法）——機器無 chromedriver、依赖重，否決。

## 6. 架構設計

### 6.1 抓取層 `bawan/sources/bsr/`

- `client.py` — `BsrClient`：
  - 每 attempt 全新 `requests.Session`；per-request timeout 15s。
  - 流程：GET `/bshtm/bsMenu.aspx` → 解析全部 `<input type=hidden>`（`__VIEWSTATE`、`__VIEWSTATEGENERATOR`、`__EVENTVALIDATION` 等）＋ captcha img `CaptchaImage.aspx?guid=<uuid>` 的 guid → GET captcha 圖片 bytes → ddddocr 分類（取 5 字元英數）→ POST 表單（hidden ＋ `TextBox_Stkno=<stock_id>` ＋ `CaptchaControl1=<code>` ＋ `RadioButton_Normal` ＋ `btnOK=查詢`）→ 回應頁找 `HyperLink_DownloadCSV` 的 href → GET CSV（utf-8-sig）。表單欄位权威参考＝`/tmp/probe_bsr_stage3.py`。
  - 回應分類（POST 回應頁，依 C9/C11 實證）：
  1. 有 `#HyperLink_DownloadCSV[href]` → 成功路徑（下載 CSV → parse）。
  2. `#Label_ErrorMsg` 含「查無資料」→ **NO_DATA、不可 retry**（同 query 重送結果相同）→ service 回 `status="no_data"` 正常結果（見 6.3）；**不快取**（下方禮貌註）。
  3. `#Label_ErrorMsg` 含驗證碼相關字樣，或無下載連結且無任何錯誤文字（舊 session silent-fail 模式實證：13314B、無連結無錯誤字）→ **可 retry** → 全新 session 重試。
  4. network transient（`requests.RequestException`）→ 可 retry。
- retry 預算：≤6 attempts（OCR miss 實證 C11；每次 miss 成本＝menu GET＋captcha GET＋失敗 POST，政府站禮貌可接受）、間隔 ≥1s 遞增（builder 微調）；耗盡 → `UpstreamUnavailable`（訊息含 attempts 與最後失敗原因）。OCR miss（≠5 字元/含非英數）同屬可 retry。
- 禮貌註（C4 细化）：有資料時同股同日快取 ≤1 請求維持；NO_DATA 不快取 → 停止交易/冷門股同日重複查詢會重抓（低頻場景、請求量以呼叫頻率為界）。
  - ddddocr **lazy import**（module import 不依賴 extra；OCR 實例 process 級 cache，模型初始化重）。
- `parser.py` — `parse_normal_csv(raw: str, expected_stock_id: str) -> list[BranchFlowRow]`：
  - strip BOM；行2 股票代碼抽 4 碼並與 expected 核對（mismatch → `UpstreamFormatError`）；左/右欄組合併；分點欄 regex `^([0-9A-Za-z]+)\s*(.*)$` 拆 code/name（name 全角空格正規化為單半角空格、strip）；price → `Decimal`；股數 → `int`（ defensively 去逗號）；空行跳過；出現第二個股票 section → `UpstreamFormatError`（v1 僅單股單 section）。
- 錯誤層級沿用 `bawan/platform/errors.py`（`InvalidArgument`/`UpstreamFormatError`/`UpstreamUnavailable`），**不新設 exception classes**。

### 6.2 Domain 層 `bawan/brokerflow/`

新 top-level 套件（`discover_tool_modules`（`bawan/platform/registry.py:216`）自動發現——非 infrastructure、有 `__init__.py` 即入列）。檔案：`__init__.py`、`types.py`、`store.py`、`service.py`、`tools.py`。

- `types.py`：`BranchFlowRow`（trade_date, stock_id, branch_code, branch_name, price, buy_shares, sell_shares）、ranking/summary 結果型別（pydantic 或 dataclass，builder 定）。
- `store.py`：SQLAlchemy table `broker_branch_flow`，挂 domain-local `MetaData`：

  | 欄位 | 型別 | 備註 |
  |---|---|---|
  | trade_date | DATE | 归属營業日（Asia/Taipei） |
  | stock_id | VARCHAR(4) | `'2330'` |
  | branch_code | VARCHAR(8) | `'1020'`/`'9A9x'` |
  | branch_name | VARCHAR(64) | 空白正規化後 |
  | price | DECIMAL(10,2) | 價格級 |
  | buy_shares / sell_shares | BIGINT | |
  | fetched_at | DATETIME | 實際抓取時間（UTC）——归属日核對/未來修正用 |

  `UNIQUE(trade_date, stock_id, branch_code, price)`＋`INDEX(stock_id, trade_date)`；upsert 沿襲 `bawan/market_data/price_history_store.py` 的 dialect-specific insert（sqlite_insert/pg_insert）＋savepoint race guard 模式（可簡化，无需 generation CAS）。
- `service.py`：`BrokerFlowService(engine)`——wiring 沿襲 `bawan/market_data/history/__init__.py:37-52` lazy pattern（`get_platform_settings()` → `create_engine_from_settings(settings.database)` → service → configure）；寫入 `session_scope(factory, sqlite_immediate=True)`、讀取 `read_only_session_scope`、`ensure_schema(engine, METADATA)` 走 `asyncio.to_thread`。職責：
  - `ensure_day_data(stock_id, trade_date)`：store 已有 (trade_date, stock) → cache hit 不重抓；否則呼叫 BsrClient → parse → upsert。
  - 歸屬日規則：今日為交易日且 now ≥ cutoff（default **16:00** Asia/Taipei——官方產製窗口 15:00–16:00 的保守端，C10；可配置；builder 定配置方式）→ 今日；否則 → 今日之前最近交易日。fetched_at 記錄實際時間供核對。NO_DATA 不快取（見 6.1 禮貌註）。
  - `ranking(stock_id, trade_date?, top_n, sort_by)` 與 `summary(stock_id, days, top_n)` 彙總邏輯（見 6.3）。
- `tools.py`：`register_tools(registrar)`（service 已 configure）；兩工具均 `@handle_api_errors()`。
- `__init__.py`：`register_tools(registrar, client=None)`——**availability check**：`try: import ddddocr except ImportError: logger.warning("brokerflow tools not registered: brokerflow extra missing (pip install 'bawan-mcp[brokerflow]')"); return`（沿襲 scheduler contract，never raise at registration）；否則 lazy wiring 后委派 `.tools.register_tools`。

### 6.3 工具契約

命名沿襲既有 `get_broker_*` 家族（無衝突：既有 `get_broker_branch_info` 是分點目錄）。

**`get_broker_branch_ranking`**（單日分點排行）
- 輸入：`stock_id`（必填，`^\d{4}$`，否則 `InvalidArgument`）；`trade_date`（選填，接受 `YYYY-MM-DD`/`YYYYMMDD`，builder 定 normalize 細節；預設＝store 中該股最新有資料日）；`top_n`（default 20，1..100）；`sort_by`（`buy_shares`（default）/`sell_shares`/`net_shares`）。
- 預設日期規則（builder check Q1 裁定）：未指定 `trade_date` → **今日歸屬日**（歸屬規則見 6.2），不在 store → 抓取入 store 後用——工具永遠至多落後一個交易日，符合策略 (a)「按需抓取」精神；repo 先例 `bawan/briefing/service.py:202-215` `_resolve_date`（省略日期→最近交易日、只查一次、不回退）。
- 明確指定 `trade_date` 行為矩陣：在 store → 直接用；＝今日歸屬日且不在 store → 抓取後用；＝今日但在發布 cutoff（16:00）前 → 網站尚未產製今日資料 → 提供**歸屬日**（最近已發布日）資料＋`note` 說明「指定日尚未發布」；過去日不在 store → 明確錯誤「該日未覆蓋——BSR 無歷史查詢，資料自首次使用日起累積；或該日無分點成交」（不静默 fallback 到別日）；非交易日（trading_calendar 判定）→ `InvalidArgument`；未來日 → `InvalidArgument`。
- 輸出：`{status: "success"|"no_data", stock_id, trade_date, sort_by, coverage:{fetched_at, note?}, rows:[{rank, branch_code, branch_name, buy_shares, sell_shares, net_shares, buy_amount, sell_amount}]}`；amount＝Σ(price×shares)（Decimal 運算、輸出 round 2）。分點彙總＝該分點所有價格級列加總。`note` 用於發布窗口降級說明（行為矩陣）；`no_data` 時回 `{status, stock_id, trade_date, message}`（無 rows）。
- 錯誤/無資料分類：格式无效代號（`^\d{4}$` 失敗）→ `InvalidArgument`；抓取失敗 → `UpstreamUnavailable`（經 `@handle_api_errors` 映射 ToolError）；網站「查無資料」（C9：代號不存在/該日無分點成交/尚未發布——三者不可區分）→ **正常結果** `status="no_data"`＋message 列三种可能並提示「僅限上市 4 碼代號，上櫃尚未支援」——no_data 是合法空答案、非工具失敗，不走 ToolError；**不快取**。

**`get_broker_branch_summary`**（近 N 日累計彙總）
- 輸入：`stock_id`（同上）；`days`（default 5，1..60）；`top_n`（default 30）。
- 行為：先 ensure 最新歸屬日資料（與 ranking 預設日期同規則——首次使用即可有當日資料入 window）；ensure 失敗降級：store 已有資料 → 提供＋note「今日資料更新失敗」，store 空 → 抛 `UpstreamUnavailable`。window＝store 中該股**最近 `days` 個有資料的 trade_date**（以覆蓋日計，非日历日）；每分點彙總 total_buy_shares/total_sell_shares/net_shares/active_days/buy_amount/sell_amount；按總活動量（buy＋sell）排序取 top_n。store 完全無該股資料（ensure 失敗但非空抛錯情境外）→ `status="no_data"`＋coverage_note 冷啟動說明。
- 輸出：`{status, stock_id, window:{requested_days, dates_present[], first_date, last_date}, coverage_note, rows:[...]}`；`coverage_note` **必須**說明實際覆蓋日數與「歷史自首次使用日起累積、BSR 無歷史查詢」——誠實覆蓋為第一-class 需求（Anti-goal）。

### 6.4 接線與依赖

- `pyproject.toml`：`[project.optional-dependencies]` 新增 `brokerflow = ["ddddocr>=1.6,<2"]`（onnxruntime/opencv/pillow 為 ddddocr 自帶 deps，linux wheel 拉 opencv-python-headless，不须明列）。
- importlinter：新增 contract `"Bawan brokerflow layers are forward-only"`（layers：`bawan.brokerflow.tools` → `service` → `store` → `types`；13→14 contracts）。既有 contracts 均 domain 內部，新 top-level 套件無衝突（已核 pyproject 全部 13 條）。
- registry 接線零修改：`discover_tool_modules` 自動收錄 `bawan.brokerflow`；`register_all_tools` 要求 `register_tools` 存在——`__init__.py` 提供。

## 7. 測試策略（TDD，先紅後綠）

- **Fixture**：探測 CSV 收進 `tests/fixtures/bsr/`（`branch_normal_2330.csv` 全檔 319KB 保留——parse 完整性测试用；excd fixture 留 v2）。
- **parser 单元**：行数＝資料行×2 欄組；code/name 拆分（全角空格、含字母 code `9A9x` 模式）；Decimal/int 转换；BOM strip；股票代號 mismatch → `UpstreamFormatError`；空行跳過。
- **client**：mock `requests.Session`（`tests/conftest.py` `block_network` 守衛已禁真網路——必须 mock）：hidden 欄位解析、captcha guid 抽取、POST payload 組成、下載連結發掘、OCR miss → retry → 成功、耗盡 → `UpstreamUnavailable`、timeout → retry 後 `UpstreamUnavailable`。
- **store**：in-memory sqlite（沿襲現有 store 测试 pattern）：upsert 冪等（同 key 覆寫 shares＋fetched_at）、unique constraint、彙總查询正確性。
- **service**：fake client；cache hit 不重抓；归属日規則（monkeypatch 時鐘：交易日 cutoff 前/後、假日顺延）；未覆蓋過去日明確錯誤；summary window 以覆蓋日計。
- **tools**：extra 缺席 → 零工具＋warning（沿襲 scheduler 測試 pattern，monkeypatch import 失败）；`InvalidArgument` 路徑（無效代號/_days 範囲外）；輸出結構断言。
- **全閘**：`PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest -q`、`lint-imports`（14 contracts）、ruff（改動檔 clean）、`spwg verify`。mypy scope 現行＝platform＋macro，brokerflow 不纳入（不強制）。

## 8. 留給 builder 的（minor，可不問用戶自决）

日期參數 normalize 細節、retry 間隔細值與 attempts 上限微調、cutoff 配置方式（env/setting）、fixture 檔名、types 用 pydantic vs dataclass、store 查詢 helper 切分、OCR 實例 cache 位置、`top_n` 邊界錯誤訊息文字。

## 9. Risks

- **R1 站點結構變更**（hidden 欄位名/CSV 欄位佈局/下載連結格式）：parser 失败显式 `UpstreamFormatError`＋清晰 log；fixture 固化現行結構為回归基准。
- **R2 ddddocr 辨識率**：miss 已實測存在（C11：2 attempts 中 1 次）→ retry 預算 6 attempts（每次全新 session）；耗盡後明確 `UpstreamUnavailable`。若未来辨識率恶化，考虑多模型/前处理（v2）。
- **R3 归属日誤標**：cutoff=16:00 依官方產製窗口（15:00–16:00，C10）取保守端，但實際發布可能偶发超窗 → 超窗時抓取到的實為前一日資料、被標為今日（CSV 無日期欄、不可検測）；store 記 fetched_at 供核對；影响僅 N 日彙總的日期标签，不影響股數資料；實作階段以實際抓取驗證 cutoff 並調整（可配置）。
- **R4 政府站 rate-limit/反爬強化**：當日快取＋禮貌間隔已緩衝；default UA 現行可用；恶化時再議 headers/節流（不在 v1 預埋）。

## 10. 規模與里程碑

專案級：約 7–9 個實作任務（fixture＋parser、client＋retry、store、service＋归属日、tools＋availability、importlinter contract、整合测试、docs/specs 綁定）。核准後流程：SPEC_BINDING（EARS specs）→ PLANNING（task 绑 spec_ids）→ READY_TO_IMPLEMENT（worktree/branch `broker-branch-flow`）→ TDD 實作 → verify → review → FINISHING。分 phase commit、中文 conventional commits。