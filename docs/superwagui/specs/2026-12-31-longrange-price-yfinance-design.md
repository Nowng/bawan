# 長程股價歷史自動切換 yfinance 來源（longrange-price-yfinance）

日期：2026-12-31
狀態：**已核准**（2026-12-31 用戶裁示「三個都 (a)，准」；設計定稿，推進 DESIGN_REVIEW → SPEC_BINDING）
作者：agent（brainstorming skill 流程）
修訂：r5（用戶核准 #11/#12/#13 皆 (a)；see §13）

## 1. Intent 與為什麼

用戶抱怨：無法順利從證交所（TWSE）抓取**大於 30 日**的股價歷史資料。實測根因（見 §4）：

- TWSE 股價資料以「月」為請求粒度（`bawan/market_data/services/price_series.py` 的 `fetch_daily_bars` 逐月抓 `STOCK_DAY`），單月約 1.31 秒；30 日以上就要串接多個月請求，任一請求被限速（429）或回空就造成資料缺口。
- 快取路徑（`PriceHistoryService` → `PriceHistoryAdapter`）對 60 日以上區間會因月抓不完整而拋
  `"Incomplete price history refresh for 2330; cached snapshot preserved"` —— 這是用戶實際經驗到的失敗。
- MCP tool `get_adjusted_price_history` 另有 `MAX_MONTHS = 12` 的人為上限，直接拒絕超過一年的區間。

目標：在**原有抓取程式**加入日期長度判斷——短區間走 TWSE（官方來源、單請求即可），長區間自動切換 yfinance（單請求取得整段歷史、速度快且無 12 個月上限），並用一張可維護的靜態代號轉換表加速轉換。

## 2. Goals / Non-goals / Anti-goals

**Goals**
1. 抓取入口依「請求跨度」自動路由：≤ 閾值走 TWSE 月抓；> 閾值走 yfinance，使用者無感。
2. 放寬 12 個月人為上限：上限以 yfinance 歷史資料的深度為主（個股可追溯到 1990 年代；加權指數 ^TWII 實測可自 1997-07-02）。
3. 建立「公司名稱 ↔ TWSE 股票代號 ↔ yfinance 股票代號」對照表：純 JSON 資料檔＋新模組管理，支援 query/search、insert、delete、replace，三種欄位都可查詢；新上市/下市可維護。
4. 修復快取路徑長區間失敗（Incomplete price history refresh）。
5. 既有測試全綠、import-linter 契約不破、spec citations/drift 不回退。
6. **對照表自動同步**：以週為週期自證交所官方 ISIN 對照表抓取，自動加入新上市、標記下市公司；查詢觸發＋提供外部模組呼叫的更新 API（用戶裁示 m07266）。

**Non-goals**
- 不改 TWSE 月抓本身的實作（僅在路由層使用）。
- 不做 Yahoo 與 TWSE 復權因子的「等價性」校正——兩種來源的復權語意各自如實呈現，文件標註來源差異。
- 不動 `md_price_bars` 快取 schema、不動 `PriceHistoryService` 的交易日感知/24 小時 refresh 邏輯（僅 provider 變強）。
- 不新增 MCP tool（對照表維護走模組 CLI；是否暴露為 tool 列後續）。
- 不改 vectorbt/optimizer 等額外依賴政策。

**Anti-goals（明確禁止）**
- 不得 silently 混用兩來源於同一快取快照：每次 refresh 由 provider 重抓整個跨度（既有 `refresh.start = min(requested[0], *cached_dates)` 行為），來源以「整段」為單位切換，不逐日混接。
- 不得讓 yfinance 失敗時靜默降級成錯誤資料：fallback 到 TWSE 必須在輸出註記。
- 不得以 monkey-patching 或修改上游套件方式實作。

## 3. 用戶裁示記錄（m07048 原文）

1. **方案選 A**：「在原有 bawan 抓歷史資料的程式裡，加入日期長度判斷，超過閾值自動切換 yfinance＋靜態代號轉換表」。
2. **閾值**：「切換閾值以資料抓取性能當分界點，例如 TWSE 一筆請求可抓 30 日，就用 30，如果一筆請求抓一年，就用一年，以使用者等待最短時間作為分界點」。
3. **轉換表**：「用 JSON（純資料），並開一個新模組來管理，因為未來會有新公司上市，也會有下市，需要有 query/search、insert、delete、replace 等操作，資料欄位至少要有'公司名稱'、'TWSE股票代號'、'yfinance股票代號'等必要的欄位，三種欄位都可以查詢，這樣可以加快轉換速度」。
4. **上限**：「上限以 yfinance 歷史資料的上限為主，yfinance 台股加權指數可以從1998年1月1日開始抓」。
5. **Q1/Q6 裁決**（m07266）：「Q1： (a)　Q6： (a) 接線」——Q1 採 (a) 保留「還原至今天」語意；Q6 採 (a) `get_technical_indicators` 接線。
6. **ticker_map 自動更新**（m07266，原文）：「因為公司可能會新增或刪除，所以 ticker_map 模組應該提供一組 API 會自動從證交所官網抓取表格，並建立或加入新的公司進 ticker map，自動更新週期以週為單位，只要使用者有任何查詢時，發現舊的資料表超過一週，就自動更新，另外也提供這組 API 可以給外部模組呼叫更新使用」。用戶同時提供 7 個官方 ISIN 對照表 URL（strMode=2 上市／4 上櫃／5 興櫃／3 債券／6 期貨選擇權／7 基金／11 指數）作為公司與股票代號参考來源。

## 4. 現況與問題（實測數據，2026-12-31）

| 量測 | 結果 |
|---|---|
| TWSE `STOCK_DAY` 單月請求（2330，三樣本） | 1.12s / 1.57s / 1.24s → **平均 1.31s/月**（每筆 20–22 rows） |
| TWSE 除權息查詢（每跨度 1 請求） | ≈1.5s |
| yfinance `2330.TW` period=max | **1.29s / 6711 rows，earliest 2000-01-04** |
| yfinance `2330.TW` start=1990-01-01 | 0.58s / 同 6711 rows |
| yfinance `2317.TW` start=1990 | 0.50s / 8536 rows，earliest 1993-01-05 |
| yfinance `^TWII`（加權指數）start=1990 | 1.22s / 7229 rows，earliest **1997-07-02**（^TSE、^TWSE 無資料） |

- 教訓：`yf.Ticker("2330")`（無後綴）回 0 rows ＋ "$2330: possibly delisted" —— **必須帶後綴**（`.TW`）。
- `.TWO` 後綴探測（2330/3130/8070/6464）全 "No data found"；但這些測試碼是否真為上櫃、或 Yahoo 對上櫃股用其他慣例，未定論。既有記錄：`bawan/sources/yahoo_analyst/client.py:20`（2026-12-24 live probe：上市 `{code}.TW`、上櫃 `{code}.TWO`；:117-125 `candidates` 同慣例；:199「404 = coverage fact」）→ r3 更新：對照表同步採慣例推導、不逐筆探測 yfinance；執行期 fallback 負責探測（見 §6.1.3）。
- 用戶裁示 #4 說加權指數「可以從 1998 年開始抓」；實測 ^TWII 自 **1997-07-02** 即有資料——以實測為準，文件如實記錄。

**閾值計算（裁示 #2 的落地）**：TWSE N 月 ≈ 1.31·N s ＋ 1.5s 除權息；yfinance ≈ 0.5–2.1s 與長度無關。交叉點 ≈ 1 個月 → **閾值 = 30 日**：跨度 ≤ 30 日走 TWSE（單請求即覆蓋）；> 30 日走 yfinance。YYYYMM 月份輸入天然對齊：1 個月跨度差恆 ≤ 30 日、2 個月 ≥ 31 日。

**抓取入口全景（接線點）**：

| 入口 | 位置 | 現況 |
|---|---|---|
| `get_adjusted_price_history`（MCP tool） | `bawan/technical/price_tools.py:148`；`MAX_MONTHS=12` @:33；`parse_months` @:120 拒 count>12 | 直呼 TWSE 月抓＋`adjust_bars` |
| `get_technical_indicators`（MCP tool） | 同上 :194；`INDICATOR_MONTHS=7` @:35 | 7 個月 ≈ 9.2s＋1.5s |
| `market_data_get_price_history` / `_batch` | `bawan/market_data/history/price_history.py:71,83` | → `PriceHistoryService`（快取快照，預設回看 365 日、24h refresh） |
| `PriceHistoryAdapter`（provider） | `bawan/technical/price_adapter.py:54` | TWSE 月抓；消費者：screening/service.py:206、screening/custom_service.py:263+336-342、market_data/market/valuation_river.py:61-62、technical/talib_tools.py:399、technical/ta_tools.py:151 |
| portfolio market adapter | `bawan/portfolio/market_adapter.py:100` | 同組合（`span_months = days//30+2`）；start=None → end−365 天 |

用戶經驗到的失敗＝快取路徑：`PriceHistoryService._validate_history`（`bawan/market_data/services/price_history.py:148`）在 provider 回傳日期不完整時拋 `"Incomplete price history refresh …; cached snapshot preserved"`；provider 是 TWSE 月抓，長跨度易被限速/缺月。

## 5. 方案

**核心：新增「跨度路由器」（router），所有既有組合點改為呼叫 router；router 依跨度選擇來源。**

- 跨度 ≤ 30 日（`RANGE_SWITCH_DAYS = 30`）→ TWSE 路徑（`fetch_daily_bars` ＋ `fetch_exright_events` ＋ `adjust_bars`，原樣保留）。
- 跨度 > 30 日 → yfinance 路徑（單請求取整段 raw OHLCV＋Adj Close＋Dividends/Stock Splits，本地合成還原與事件）。
- yfinance 失敗（網路/429/空）→ **fallback 回 TWSE 月抓**，輸出加來源註記；TWSE 也失敗 → 既有錯誤行為。
- 代號轉換：對照表模組（§6.1）提供 `twse_code → yf_symbol`；表內查無時執行執行期 fallback（先試 `.TW` 再試 `.TWO`，記錄結果並提示可入表）。

備選方案（否決理由）：
- B「全部改走 yfinance」：短區間 TWSE 官方來源比較權威且單請求已夠快；且 Yahoo 對上櫃股覆蓋未定。
- C「新開一個 MCP tool」：用戶裁示 #1 明確選「在原有程式加判斷」，不增加 tool 面積。

## 6. 設計

### 6.1 代號對照表模組 `bawan/sources/ticker_map/`

新套件（pure data ＋ thin logic），兩大職責：**(1) 靜態對照表 CRUD/查詢；(2) 自證交所官方 ISIN 對照表自動同步**（用戶裁示 m07266）。

#### 6.1.1 資料檔（my call #11：in-package ＋ meta sidecar）

**純資料檔**（用戶裁示 #3），拆兩檔（r3 Q2 resolution）：

- `bawan/sources/ticker_map/data/ticker_map.json` —— **入版控**（in-package；先例 `bawan/macro/data/cbc_catalog.json`；`pyproject.toml:72-73` wheel 只包 `bawan/`，放 root `data/` 會隨 wheel 漏失）：
```json
{
  "schema_version": 1,
  "entries": [
    {
      "company_name": "台積電",
      "twse_code": "2330",
      "yf_symbol": "2330.TW",
      "market": "上市",
      "origin": "isin_sync",
      "delisted": false,
      "updated_at": "2026-12-31T12:00:00+08:00"
    }
  ]
}
```
- `bawan/sources/ticker_map/data/sync_meta.json` —— **gitignored sidecar**（每週同步寫入 `last_sync`/`last_sync_attempt`，入版控會造成 git churn）：`{"last_sync": "…", "last_sync_attempt": "…"}`。

欄位：`company_name`（公司名稱）、`twse_code`（TWSE股票代號）、`yf_symbol`（yfinance股票代號）＝用戶要求三欄位；`market`（上市/上櫃/興櫃）；`origin`（`isin_sync`＝同步產生｜`manual`＝手動 insert）；`delisted`（下市標記，僅 sync 管理）；`updated_at`。`schema_version` 留 ticker_map.json；`last_sync`（成功同步時間）、`last_sync_attempt`（含失敗嘗試，供冷卻）住 sidecar。替代 (b)：全檔 gitignored（fresh clone 首查須抓 10–30MB 頁面建表）。

#### 6.1.2 `store.py` —— CRUD/查詢＋freshness 守衛

- `TickerEntry` dataclass（上述全欄位）。
- 延遲載入（首次使用讀 JSON 建記憶體索引）＋ `threading.Lock` 保護寫入；寫入＝atomic（tmp 檔＋`os.replace`），維持「純 JSON 可手改」。
- **跨進程 staleness（r3 Q3 自決）**：讀檔檢查檔案 mtime——外部修改（CLI/他進程手改）→ reload 重建索引；寫入採 **merge-on-write**（重讀最新檔、套用本次變更、atomic 寫回），避免覆寫外部變更。
- API：`lookup_by_twse(code) -> TickerEntry | None`；`search(term) -> list[TickerEntry]`（**三種欄位都可查**：名稱子字串、TWSE 代號、yfinance 代號）；`insert(entry)`（重複 twse_code 拋錯）；`delete(twse_code)`；`replace(entry)`（upsert 語意）。
- **freshness 守衛（週期＝7 天，用戶裁示）**：查詢入口（`lookup_by_twse`/`search`）先過 `ensure_fresh()` —— `last_sync`（讀自 sync_meta sidecar）為空或距今超過 7 天 → 觸發一次同步（§6.1.3）；同步失敗（含網路失敗）→ **提供舊資料＋log warning**，查詢永不被阻斷。single-flight lock 避免併發重複同步。
- **失敗冷卻**：同步失敗記錄 `last_sync_attempt`；**30 分鐘內不重試**（避免停電期間每次查詢都抓 10MB 級頁面；my call #9）；冷卻過後由下一次查詢觸發重試。
- 執行期後綴 fallback：`resolve_yf_symbol(code)` —— 表內有 → 用表內 yf_symbol（`delisted` 項目仍回傳，由呼叫端決定）；表內無 → 回候選清單 `f"{code}.TW"`、`f"{code}.TWO"`（探測由呼叫端執行，見 §5）。
- **Recovery path（r3 Q1 裁決）**：表內 symbol yfinance 抓取失敗 → router 先試**另一 suffix**（`.TW`↔`.TWO`）一次 → 仍失敗 → TWSE fallback（興櫃無 TWSE 月抓路徑 → 既有「查無」錯誤）。

#### 6.1.3 `sync.py` —— 證交所官方 ISIN 表同步（用戶裁示 m07266）

- **資料來源**（官方 ISIN 對照表，**Big5/cp950 編碼**；實測探測 2026-12-31）：

  | strMode | 官方表 | 擷取分節（實測列數） | market |
  |---|---|---|---|
  | 2 | 本國上市證券 | 股票（1060）、ETF（261）、創新板（31） | 上市 |
  | 4 | 本國上櫃證券 | 股票（906）、ETF（119） | 上櫃 |
  | 5 | 本國興櫃證券 | 全部（374，無分節） | 興櫃 |

  **排除**（my call #7）：權證（42186＋13047 列，佔頁面體積絕大部分）、ETN、TDR、特別股、受益證券（REIT/ABS），及 strMode=3（債券）、6（期貨選擇權）、7（基金 CIO*）、11（指數 IN*——yfinance 指數代號如 ^TWII 無法由 ISIN 派生；指數映射屬另一途徑）。
- **抓取**：`requests`（sources 層慣例，先例 `bawan/sources/twse/stock_day.py`）；URL `https://isin.twse.com.tw/isin/C_public.jsp?strMode={2,4,5}`；**三 mode 平行抓取**（my call #12：合計 ~12MB、實測 ~5s；預設查詢觸發阻擋式內嵌同步，用戶可否決）。
- **解析**（my call #8：regex、零新依賴）：cp950 解碼；掃描 `<tr>` —— **單一 `<td>` 列＝分節標題**（如「股票」「ETF」），7 欄列＝資料；第一欄以全角空格 `\u3000` 切割 → 代號＋名稱（實測格式 `'1101\u3000台泥'`）；代號取 4 位數字（股票/ETF）。regex 解析已於真實頁面預驗證（2026-12-31 實測通過）。TWSE 改版致解析異常 → 拋具名例外、**保留舊表＋log**（永不寫半套資料）。
- **合併策略**（用戶裁示「建立或加入新的公司進 ticker map」）：
  - 官方表有新代號、表內無 → **insert**：`origin=isin_sync`、`yf_symbol` 慣例推導（**上市→`{code}.TW`、上櫃/興櫃→`{code}.TWO`**——對齊 my-call #10，r3 Q1；**不逐筆探測 yfinance**——數百筆新代號會觸發限速；執行期 recovery path 保底，§6.1.2）。
  - 表內 `origin=isin_sync` 但官方表查無 → **標記下市**（`delisted=true`，保留項目：歷史價格查詢仍需要）；`origin=manual` 項目不受 sync 影響。**router 語意（r3 Q4 自決）**：delisted≠unavailable——router 以 stored symbol 照常服務（歷史價格仍需要）；delisted 旗標僅供 CLI `status` 展示，不干預查詢。
  - 官方表名稱/市場有變 → 更新 `company_name`/`market`（僅 `origin=isin_sync` 項目）。
  - 同步成功 → 更新 `last_sync`；回傳 `SyncResult{added, updated, delisted, duration}` 並 log 摘要。
- **外部呼叫 API**（用戶裁示）：`sync_ticker_map(force: bool = False) -> SyncResult` 於套件 `__init__` 匯出；`force=True` 無視週期與冷卻強制同步。外部模組（如股價 router、維護排程）可明確呼叫。
- CLI：`python -m bawan.sources.ticker_map {sync|status|search|insert|delete|replace}` —— `sync`＝手動觸發（含 `--force`）；`status`＝last_sync/attempt/項目統計。**`seed` 子命令裁除**：初始建表由 `sync` 完成（官方 ISIN 表即權威來源，取代原「TWSE/TPEx 清單＋逐筆探測」構想）。不暴露 MCP tool。

### 6.2 yfinance 資料來源模組 `bawan/sources/yfinance/`

- `daily_bars.py`：`fetch_range(symbol: str, start: date, end: date) -> RangeBars`。
  - `yf.Ticker(sym).history(start=…, end=end+1日（exclusive）, auto_adjust=False, interval="1d")` → raw OHLCV＋`Adj Close`＋`Dividends`＋`Stock Splits` 欄位。
  - 回傳 bawan 自有型別（Bar 序列＋調整因子序列＋事件序列），**sources 層不得 import yfinance 型別到模組外**（lazy import：函式內 `import yfinance`，先例 `bawan/portfolio/service_risk.py:353`——該檔已直接用 yfinance，**留 scope 外（r3 Q7）**，僅引為先例）。
- **命名注意**：`bawan/sources/yfinance/` 與第三方套件名 `yfinance` 並列 shadow（absolute imports 下可用但易混淆）——接受，標註於此。
  - 空結果/異常 → 拋具名例外（讓 router 決定 fallback），不靜默回空。
- 依賴政策（**my call，用戶可否決**）：yfinance 從 `[project.optional-dependencies] market_data` 升級為**主依賴** `[project.dependencies]`。理由：長程抓取成為核心行為，不是選用配備；yfinance 是輕量純 Python 依賴。若用戶不同意，替代方案＝保持 extra；yfinance 不可用時 router fallback TWSE 並註記。

### 6.3 跨度路由器 `bawan/market_data/services/price_range.py`

- `RANGE_SWITCH_DAYS = 30`（裁示 #2）。
- `fetch_adjusted_range(client, code: str, start: date, end: date) -> AdjustedRange`：
  - `AdjustedRange`：`source: Literal["twse","yfinance"]`、`market`（**統一語域：上市/上櫃/興櫃/unknown**——r3：entry schema 語域＋查無＝`unknown`；不使用 `None`）、`name`、`bars`（raw）、`adjusted`（還原後）、`events`（除權息事件）、`notes: list[str]`（來源註記，例如「yfinance 來源（TWSE 限速 fallback）」）。tool 輸出標頭【{name}({code}) {market}…】以此語域。
  - 路由邏輯：`span_days = (end - start).days + 1`；`≤ 30` → TWSE 組合（原 `fetch_daily_bars`＋`fetch_exright_events`＋`adjust_bars`）；`> 30` → 對照表解析 yf_symbol → `fetch_range`；失敗 → recovery（試另一 suffix 一次，§6.1.2）→ 仍失敗 → **capped fallback（my call #13）**：估算 TWSE 時間＝跨度月數×1.31s；**＞30s（≈跨度＞24 個月）→ 不 fallback**，回錯誤＋note「yfinance 失敗且區間過長，TWSE fallback 預計超過 30s，請縮短區間或稍後重試」；否則 → TWSE 組合＋note（興櫃無 TWSE 路徑→既有錯誤）。
  - 同步函式（呼叫端既有 `asyncio.to_thread` 模式不變）。
- 位置於 `market_data/services/`（向下 import `sources/*` 合規；`technical/price_adapter`、`portfolio/market_adapter` 現已 import `market_data`，方向不變；`price_tools.py` 為 tool 層，不在 import-linter forward-only 清單）。

### 6.4 接線點（四處，模式相同：組合替換為 router 呼叫）

1. `bawan/technical/price_tools.py` `get_adjusted_price_history`：改呼 router；**移除 `MAX_MONTHS=12` 上限**（保留 `parse_months` 格式驗證）；輸出加來源行（TWSE 或 yfinance＋調整說明）。`get_technical_indicators`：7 個月 > 30 日 → 同走 router（**已裁決 m07266 Q6a：接線**；同一閾值原則、同一檔案、共用 router 消除重複；fallback 保護可用性；docstring 更新）。
2. `bawan/technical/price_adapter.py` `PriceHistoryAdapter.get_price_history`：改呼 router —— **修復 Path B**（快取路徑長區間失敗）。快取語意不變：service 仍以整段跨度重抓、`_validate_history` 仍驗證交易日覆蓋；provider 換強後 365 日預設回看單請求完成。
3. `bawan/portfolio/market_adapter.py` `get_price_history`：同組合改呼 router（start=None → end−365 天路徑自動受益）。
4. `bawan/market_data/history/simple.py` `get_stock_history`：單月路徑（≤30 日）——**不改**。

### 6.5 復權語意（yfinance 路徑）

**已裁決（m07266 Q1a）：保留「還原至今天」語意。** yfinance `Adj Close` 相對於最新資料日計算，`raw × (AdjClose/Close)` 天然即「還原至今天」；事件窗口由第一根 bar 延伸至今日（對齊 TWSE 路徑），輸出再 slice 回 `[start, end]`。**實作時須實測驗證**：`history(start, end)` 回傳的 AdjClose 相對於最新資料日（非 range 末日）調整。

- raw OHLCV ＝ `auto_adjust=False` 原始欄位；**adjusted OHLC ＝ raw × (Adj Close / Close) 逐列**（向後調整：舊價縮小、最新日 ratio=1，方向與 TWSE 還原一致）。
- 除權息事件由 `Dividends` / `Stock Splits` 欄位**合成**：kind 區分 除息/除權/權息；`close_before` ＝ 前一日 raw close；factor 由 Adj Close 比率跳躍推導（f_e = R_{e-1}/R_e，R_d = AdjClose_d/Close_d）；`reference = close_before × factor`。**標記為合成近似值**（非 TWSE 公告參考價），tool 輸出加來源註記。
- 快取快照備註（my call）：`md_price_bars` 不動 schema；長區間 refresh 後快照內價格為 Yahoo 調整語意——`price_adapter.py` docstring 既有「yfinance→TWSE Adjusted price equivalence caveat（impl-map Risks #2）」已記錄此等價性風險，文件重申。

### 6.6 上限（裁示 #4）

- 移除 12 個月人為上限；yfinance 路徑「有資料就回」：個股最早可到 1990 年代（實測 2330 自 2000-01-04、2317 自 1993-01-05）；加權指數 ^TWII 自 1997-07-02（用戶說 1998-01-01，以實測為準）。
- 請求早於最早資料 → 回傳既有資料＋範圍註記；完全無資料 → 既有「查無」錯誤。

## 7. 測試策略（TDD，先紅後綠）

- **unit**（既有 autouse 網路禁網契約 `tests/conftest.py` 內，mock 邊界）：
  - router：跨度 30/31 日邊界路由正確；TWSE 路徑組裝不變；yfinance 失敗 → recovery（另一 suffix）→ capped fallback 判斷（＞30s 不 fallback）→ 兩源皆失敗 → 既有錯誤。
  - ticker_map：search 三欄位、insert 重複拋錯、delete/replace、atomic 寫入、`resolve_yf_symbol` fallback 順序；**跨進程**（r3 Q3）：外部改檔後 reload＋merge-on-write 不覆寫手改；**delisted 項目 router 照常服務**（r3 Q4）。
  - ticker_map sync（ISIN）：parser fixture（三 mode 各存 cp950 HTML 小樣本入 tests/fixtures）→ 分節/代號/名稱解析正確（含全角空格切割、分節標題列辨識）；合併：新代號 insert（慣例推導 yf_symbol）、下市標記、manual 項目不受影響；週期：`last_sync` 超過 7 天才觸發、未過期不觸發；失敗冷卻（30 分鐘內不重試）；single-flight 併發鎖；同步失敗 → 服務舊資料＋log。
  - yfinance 模組：mock `yf.Ticker.history` 回 fixture 欄位 → raw/adjusted/events 合成正確（含除息日 factor、無事件日 events 空）。
  - `price_tools`：`parse_months` 放寬後 >12 月不再拒；輸出含來源行。
  - `PriceHistoryAdapter`/portfolio adapter：router 替換後既有 contract 測試不破。
- **integration**（既有 `-m 'not integration'` 預設 deselect）：真實 yfinance 抓 2330.TW 長區間、^TWII 起始日；Yahoo/TWSE 行事曆對齊驗證（Path B `_validate_history` 日期覆蓋）。
- 既有測試全綠（不寫死數字，以實際執行為準；builder-check r3 實測 3816 selected＋223 deselected）；`lint-imports` 契約全 kept；ruff 無新增錯誤。

## 8. Spec / citations 影響（SPEC_BINDING 階段處理）

- 新模組（price_range、ticker_map、sources/yfinance）→ 新 requirement specs。
- 既有 specs 引用點需重錨：`price_tools.py`（MAX_MONTHS 移除、函式行移）、`price_adapter.py`、`portfolio/market_adapter.py`、`price_series.py`（若 docstring/註解變動）。實作完成後以 `spwg verify`（citations＋drift）綠燈為階段邊界。
- 設計文件即本文件；spec 記錄來源引用本文件行號。

## 9. My-call 清單（用戶可逐項否決）

1. yfinance 升主依賴（替代：留 extra＋fallback）。
2. ~~`get_technical_indicators`（7 個月）一併接線~~ —— **已裁決（m07266 Q6a）：接線**。
3. 對照表初始欄位含 `market`（上市/上櫃）（用戶說「至少」三欄位，此為附加）。
4. 除權息事件合成採「Adj Close 比率推導＋標記近似」（替代：yfinance 路徑不回 events、只回調整後價格）。
5. 維護入口＝模組 CLI `python -m bawan.sources.ticker_map`（替代：MCP tool 或 scripts/ 目錄）。
6. 表內查無時執行期探測 `.TW`→`.TWO`（替代：查無直接報錯要求先入表）。
7. **同步範圍**＝strMode 2（股票/ETF/創新板）、4（股票/ETF）、5（全部）；排除權證/ETN/TDR/特別股/受益證券與 mode 3（債券）、6（期貨選擇權）、7（基金）、11（指數，yfinance 指數代號無法由 ISIN 派生）。替代：全表收錄（權證佔 97% 列數、對股價抓取無意義）。
8. **ISIN 解析用 regex**（零新核心依賴；模板已於 2026-12-31 真實頁面預驗證）而非 beautifulsoup4（現僅存在 brokerflow extra，用之需升主依賴）。替代：bs4 升主依賴。
9. **同步失敗冷卻 30 分鐘**（避免停電期間每次查詢都抓 10MB 級頁面）。替代：每次查詢重試（停電時慢）或更長冷卻。
10. **興櫃 yf_symbol 慣例＝`.TWO`**（未驗證，執行期 recovery path 保底）；興櫃股無 TWSE 月抓路徑，對照表項目僅供查詢用途。替代：興櫃不納入同步範圍。
11. **資料檔位置（r3 Q2）**：entries 檔 in-package 入版控（`bawan/sources/ticker_map/data/ticker_map.json`，先例 `bawan/macro/data/cbc_catalog.json`；wheel 只包 `bawan/`）＋同步 meta 為 gitignored sidecar（`sync_meta.json`，免每週 git churn）。替代：全檔 gitignored（fresh clone 首查抓 10–30MB 頁面建表）。—— **已裁決：(a)**（2026-12-31）
12. **同步觸發模式（r3 Q5）**：預設＝查詢觸發**阻擋式內嵌同步**＋三 mode 平行抓取（~12MB/~5s、每週一次）；用戶於每週第一次查詢會經歷一次等待。替代：serve-stale＋背景刷新（查詢不等、新資料慢一拍）。—— **已裁決：(a)**（2026-12-31）
13. **TWSE fallback 上限（r3 Q6）**：估算 TWSE 時間（跨度月數×1.31s）＞30s（≈跨度＞24 個月）→ 不 fallback、回錯誤＋note（避免 60+ 月請求 ≈80s+ 爆掉 MCP tool timeout＋429 風險）。替代：不設上限（長區間 fallback 仍嘗試、可能 timeout）。—— **已裁決：(a)**（2026-12-31）

## 10. 風險與緩解

| 風險 | 緩解 |
|---|---|
| Yahoo 限速（實測曾見 429） | fallback TWSE＋註記（capped，my call #13）；yfinance 請求自帶 retry 政策留 builder（不 monkey-patch） |
| Yahoo 上櫃股覆蓋未定（.TWO 探測無資料） | sync 慣例推導（上市→.TW、上櫃/興櫃→.TWO）＋執行期 recovery 探測記錄；查無時 fallback 規則（my call #6）；文件如實記錄 |
| Yahoo/TWSE 行事曆對齊（Path B `_validate_history` 要求 supplied ⊆ sessions∪cached） | integration 測試驗證；必要時 adapter 層過濾非 session 日期（留 builder） |
| 快取快照復權語意混用（TWSE 還原 vs Yahoo 調整） | 整段切換不逐日混接；快照 refresh 全段重抓；docstring 等價性 caveat 既有 |
| 依賴升級影響安裝面 | my call #1 讓用戶裁決 |
| 每週第一次查詢觸發 ISIN 同步（~12MB 下載，實測 strMode=2 10.4MB/4.4s；三 mode 平行 ~5s，my call #12）→ 用戶會經歷一次等待 | 接受（用戶裁示：查詢觸發）；single-flight＋失敗冷卻避免放大；開機預抓取列未來選項（本設計非 goals） |
| TWSE ISIN 模板改版 → regex 解析失敗 | 具名例外＋保留舊表＋log warning（永不寫半套）；查詢服務不間斷（服務 stale 資料） |
| 新代號慣例推導 yf_symbol 可能錯（上櫃/興櫃覆蓋未定） | 執行期 fallback（.TW→.TWO 探測）保底＋log 提示入表 |

## 11. 交付規則

一分支一階段一 commit（中文 conventional commit，訊息標階段＋item 號）；每階段邊界跑 pytest / lint-imports / ruff / spwg verify；全綠 → REVIEWING → FINISHING。分支自 `main` 切出（建議名：`longrange-price-yfinance`）。

---

## 12. Builder-check 處理記錄（r2，2026-12-31）

子代理（builder-check，runId `del_myb91z44_oj9j`）核對本文件與實際原始碼後提出 6 個「會迫使猜測、猜錯代價大」的問題。分桶：**4 個 agent 自行決定**（§12.1），**2 個帶回用戶裁決**（§13）。

### 12.1 自行決定（minor resolutions）

- **Q2 日期映射**（跨度 30/31 日邊界）：`parse_months` 的 YYYYMM 轉路由器 date 採「起始月**第一天** ～ 結束月**最後一天**」；`end_month` 空白 → 解析至**今日**。此映射下 §5「1 個月跨度差恆 ≤30 日、2 個月 ≥31 日」成立（若用首日～首日，2 月查詢會誤路由到 TWSE）。§7 邊界測試以此為準。
- **Q3 seed 範圍含 ETF**：`get_adjusted_price_history` docstring 即 advertise 0050（元大台灣 50），故 seed 收錄 TWSE/TPEx 清單中的 ETF；`market` 欄位仍分上市/上櫃（ETF 依其掛牌交易所歸類）。**r3 更新**：`seed` 子命令已裁除——初始建表改由 `sync` 完成（官方 ISIN 表即權威來源）；ETF 收錄語意維持（strMode 2/4 的 ETF 分節均在同步範圍內，§6.1.3）。
- **Q4 對照表 miss 的 name/market 來源**：表內查無但 yfinance 成功（新上市介於兩次同步之間）→ `name` 取 yfinance ticker info、`market` 標 `unknown`（或依代號區間推斷）＋ log warning 提示補入對照表；**不**額外呼叫 TWSE 基本資料接口（避免路由器新增依賴）。
- **Q5 fallback 註記通道**：§2「fallback 必須在輸出註記」套用於**用戶面 tool 路徑**（`get_adjusted_price_history` 有 notes 輸出通道）；快取/適配器路徑（接線點 2–3）回傳的 DataFrame 契約固定為 `Open/High/Low/Close/Volume`、無 notes 通道 → 來源切換以 **logging** 標記，不觸及 `PriceHistoryService` wiring（符合 §2 Non-goals）。

### 12.2 帶回用戶裁決（Theirs）

見 §13。

### 12.3 Builder-check r3 處理記錄（2026-12-31，runId `del_mybai857_1tjp`）

r3 文件（整合 m07266 裁示：Q1/Q6 已決＋ISIN 自動同步設計）覆核。七題分桶：

- **自決（3）**：
  - **Q1 興櫃 suffix 矛盾**：§6.1.3 原寫「上市/興櫃→.TW」與 my-call #10（興櫃＝.TWO）矛盾 → 對齊 #10：**上市→.TW、上櫃/興櫃→.TWO**；＋recovery path（§6.1.2/§6.3：表內 symbol 失敗→試另一 suffix 一次→TWSE fallback；興櫃無 TWSE 路徑→既有錯誤）。
  - **Q3 跨進程 staleness**：CLI/手改於他進程，server 寫回會 silently 覆寫 → mtime-based reload＋merge-on-write（§6.1.2，§7 測試）。
  - **Q4 delisted 語意**：router 以 stored symbol 照常服務（歷史價格仍需要）；delisted 旗標僅供 CLI/status 展示（§6.1.3，§7 測試）。
- **帶回用戶（新 my-call，3）**：Q2 資料檔位置→**#11**；Q5 同步延遲模式→**#12**；Q6 TWSE fallback 無上限→**#13**（見 §9）。
- **留 scope 外（1）**：Q7 `service_risk.py:353` 已用 yfinance（lazy import＋graceful degradation）——留本設計 scope 外，僅引為先例（§6.2）。
- **錨點校正**（對源碼驗證）：`get_adjusted_price_history` :163→**:148**；`get_technical_indicators` :208→**:194**；`INDICATOR_MONTHS` @:34→@**:35**（`MAX_MONTHS=12` @:33 不變）；`PriceHistoryAdapter` :49→**:54**；`service_risk` lazy import :348→**:353**；測試數 3692→**3816 selected＋223 deselected**（不寫死）。
- **coherence/正體字修正**：§4 補引 `bawan/sources/yahoo_analyst/client.py:20`（2026-12-24 live probe suffix 慣例）；`AdjustedRange.market` 語域統一（上市/上櫃/興櫃/unknown，廢 `None`）；套件命名 shadowing 註記（§6.2）；簡體→正體統一（带→帶、恒→恆、契约→契約、两→兩、阶段→階段、请求→請求、如实→如實、切换→切換、变动→變動、边界→邊界、个月人为→個月人為、导出→匯出、即advertise→即 advertise、两次→兩次）；「seed 實測探測」等措辭更新為 sync 語意（seed 子命令已裁除）。

## 13. 用戶裁決記錄（r5：四題已決，原文保留）

### #11 資料檔位置／#12 同步觸發模式／#13 TWSE fallback 上限 —— **已裁決：皆 (a)**（2026-12-31）

**用戶裁示原文**：「三個都 (a) ，准」

- **#11 (a)**：entries 檔 in-package 入版控（`bawan/sources/ticker_map/data/ticker_map.json`）＋同步 meta gitignored sidecar（`sync_meta.json`）。
- **#12 (a)**：查詢觸發**阻擋式**內嵌同步＋三 mode 平行抓取（~12MB/~5s、每週一次）。
- **#13 (a)**：capped fallback——估算 TWSE 時間＞30s（≈跨度＞24 個月）→ 不 fallback、回錯誤＋note。

設計定稿；推進 pipeline（DESIGN_REVIEW → SPEC_BINDING）。

### Q1 還原「至今天」語意是否保留？ —— **已裁決：(a) 保留**（m07266）

**問題**：現有 `get_adjusted_price_history`（bawan/technical/price_tools.py:181）的除權息事件窗口是「第一根 bar 的 day ～ **今日**」（程式碼註解：還原要考慮查詢區間之後到今天的除權息，否則較早的價格會少乘後面的因子），即「還原至今天」。但路由器若只抓 `[start, end]` 並在 range 內錨定調整，高股息股跨多年區間的還原價會不同、事件清單變短，且 30 日閾值兩側語意不一致（20 日跨度 → TWSE 還原至今天；31 日跨度 → yfinance range-bounded）。

**agent 建議**：**保留「還原至今天」語意**。機制：yfinance 的 `Adj Close` 本身相對於**最新資料日（live 查詢即今日）**計算，故 `raw × (AdjClose/Close)` 天然就是「還原至今天」——路由器**不需**額外的 adjust-through 參數；事件窗口由第一根 bar 的 day 延伸至今日（對齊 TWSE 路徑），輸出再 slice 回 `[start, end]`。如此保留既有 tool 契約、且避免閾值兩側語意翻轉。**實作時需實測驗證**：yfinance `history(start, end)` 回傳的 AdjClose 是相對於最新資料日（非 range 末日）調整。

**請裁決**：(a) 照建議保留「還原至今天」（agent 預設）；或 (b) 改為 range-bounded 調整（range 內錨定）。

### Q6 `get_technical_indicators`（7 個月）是否一併切換 yfinance？ —— **已裁決：(a) 接線**（m07266）

**問題**：這是 §9 my-call #2，但 builder 指出它與文件自身理由相左——§5 保留 ≤30 日走 TWSE 的理由是「官方來源比較權威」，而 `get_technical_indicators` 預設抓 7 個月（> 30 日），若接線路由器，其**預設資料來源會從 TWSE 改為 Yahoo**，指標值（MA/KD/RSI/MACD）因 Yahoo 還原語意而與 TWSE 還原有些微差異，且每次呼叫增加 Yahoo 限速暴露。

**兩個選項**：
- **(a) 接線**（7 個月 → Yahoo）：指標計算快（~1s vs 現行 9–11s），但 headline 指標工具的預設來源改為 Yahoo、數值與 TWSE 還原有些微差異。
- **(b) 不接線**：指標維持 TWSE 路徑（9–11s、官方權威），路由器只服務其余 3 個接線點。

**agent 傾向**：取決於您對「速度 vs 來源權威」的優先序。指標是計算值（MA/KD/RSI/MACD），還原語意的細微差異通常不改變訊號方向，且您原始訴求是抓取速度/能力，故 agent 預設傾向 **(a) 接線**；但這會改變 headline 工具的預設來源，明確標記請您確認或否決。

**請裁決**：(a) 接線（agent 預設）；或 (b) 不接線、指標維持 TWSE。

（已裁決：(a) 接線——m07266。）