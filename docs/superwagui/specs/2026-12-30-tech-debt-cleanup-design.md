# 技術債清理設計（Tech-Debt Cleanup Design）

日期：2026-12-30
狀態：已審查修正（2026-12-30 builder-check：審查員以 code 證據提出 3 題、皆已裁決並寫入文件；使用者核准規劃並指示繼續，m01516/m01534）
范围：bawan-mcp v4.1.3（336 py 檔 / ~53k 行 / 791 specs）

## Intent 與 Why

bawan 由多套 MIT 授權專案整併而來，每套帶來不同的設計哲學，導致 API 形状、錯誤處理、訊息文化不一致。扫描证实的最大文化分裂：**兩種錯誤回應慣例并存**——122 個工具經 `@handle_api_errors` 拋 `ToolError("查詢失敗: …")`，另 23 個檔案回傳 `{"status": "error", "error": …}` dict，MCP client 看到兩種失敗形状。另有無效的 layering 契約、未配置的型別檢查、1969 個測試警告、兩個真正的複雜度 outlier、與長 range fetch 被上游節流中斷的強健性缺口。

使用者目標（m01428、m01516）：**趁現在把技術債全部清掉，統一文化，讓後續新增功能有乾淨地基。**

## Goals

1. 錯誤處理統一為單一慣例（`ToolError`）。
2. 消除已確認死碼與vestigial hooks。
3. Layering 契約真正生效（import-linter 補齊 forbidden 清單）。
4. 核心模組啟用 mypy。
5. 測試警告清零或文件化（vectorbt 上游例外）。
6. 兩個複雜度 outlier 重構（行為保持）。
7. 長 range 價格 fetch 強健化（月級失敗處理：retry/backoff＋區分 no-data 與 throttled；diagnose-first）。

## Non-goals

- **新資料來源 provider**：延後到清理完成後（那是新功能，與「清理是為了好加功能」互相抵觸；使用者已接受此建議）。
- 上游套件（vectorbt/pandas）的修正——只 upgrade 或文件化 suppression，不改上游原始碼、不 monkey-patch。
- 平坦 factory-spec 表格的重寫（`bawan/platform/factory.py` 驅動的 register_tools 長度多為資料表，非邏輯債）。
- 任何超出「修債」范围的行为变更。

## Anti-goals（技術上成功也算失敗的方向）

- 未經 spec＋測試保護就改變 MCP client 可見的錯誤形状。
- 清理過程中引入新依賴或新功能表面。
- 把刻意的設計當 bug 修（見 Constraints 的 warn-not-raise 守衛）。

## Constraints

- Python 環境：pandas 3.1.2、vectorbt 1.2.2（`backtesting` extra）、numpy≥2.5.3。
- 每階段邊界必須：3692 tests green、import-linter 13 contracts KEPT、ruff clean、spec citations/drift 不退化。
- `bawan/platform/db.py:171 _warn_sqlite_uri_params` 是 2026-12-23 整合輪刻意加的 **warn-not-raise** 守衛（文件string明言 "The user opted for warn-not-raise"）——不可改成 raise；修法是把 URL 補 `uri=true` 或清掉多餘 URI 參數，讓守衛不再 fired。
- 測試網路守衛（`tests/conftest.py:16-27`）的 autouse 阻斷契約必須保留，只擴大覆盖面（httpx）。
- 每個債務項目最終綁成 EARS spec node（`.superwagui/specs/`），走 spwg-plan-with-specs。
- 一條分支、每階段一個 commit（使用者核准的交付方式）。

## Approaches（使用者已選）

六階段，風險遞增、保護先行：機械清理→護欄→行為統一→結構重構→型別收尾→fetch 強健。

| 階段 | 內容 | 風險 |
|---|---|---|
| 0 機械清理 | 死碼、__all__、resolver 合并、.md 搬遷、noqa 理由、serde log、註解、httpx 守衛、infer_freq | 零行為變更 |
| 1 護欄 | import-linter 空契約補真實清單 | 零 |
| 2 錯誤統一 | 23 檔案 dict→ToolError（TDD：先契約 spec＋錯誤形状測試） | 最大行為變更 |
| 3 複雜度重構 | macro/tools.py session helper；signals.py dispatch table | 中（測試護航） |
| 4 型別＋警告 | mypy（platform/＋macro/）、db.py URI、vectorbt、httpx 守衛收尾 | 中 |
| 5 fetch 強健 | 月級失敗處理（diagnose-first→retry/backoff） | 中 |

順序理由：機械清理先清場→護欄先立→錯誤統一在測試保護下做大手術→重構在錯誤形状定型後做→型別收尾→fetch 強健最後（新功能性質，不阻擋其他）。

## Phase 0 — 機械清理（零行為變更）

| # | 項目 | 位置 | 修法 |
|---|---|---|---|
| 0.1 | 死函數 `cached_date_range` | `bawan/market_data/price_history_store.py:240` | 刪除（全 corpus 零引用） |
| 0.2 | 死函數 `build_all` | `bawan/evals/tool_surface/seed.py:158` | 刪除（只有 `seed.build` 被呼叫，如 `agent_server.py:48`） |
| 0.3 | 死函數 `utc_now` | `bawan/research/agents/synthesis.py:396` | 刪除 |
| 0.4 | vestigial `OPENAPI_PACKAGES` | `bawan/platform/registry.py:216,282` | 移除 export 與 `_is_openapi_package()` hook（空 tuple 令其恒 false） |
| 0.5 | harness `__all__` 過寬 | `bawan/evals/harness.py:386` | 裁剪至實際被消費的名稱（AgentRunner/EvalRun/JudgeFn/SeedResult 零外部引用） |
| 0.6 | FINMIND token resolver 重複 | `bawan/research/config.py:105 _resolve_finmind_api_token() -> SecretStr\|None` vs `bawan/derivatives/options/live_source.py:155 _resolve_finmind_token() -> str\|None` | 單一 resolver 放共享模組、回傳 `SecretStr`，call site 自行 unwrap |
| 0.7 | 34 個 .md 在 package 內→**搬 33** | `bawan/p3e-porting-contract.md` 等 | 搬去 `docs/`（隨 package 安裝是多餘的）；spec citations 引用路徑需同步重錨；搬前 grep code 註解對搬走路徑的引用並同步更新。**例外：`bawan/evals/tool_surface/agent/bawan-eval-client.md` 不搬**——執行期資產（`agent_trace.py:25,177` 執行時讀 `HERE/"agent"/"bawan-eval-client.md"`），與消費者同址；搬走會 silent break evals CLI（3692 tests 未必抓得到）。其余 evals .md（`evals/assets/failure_modes.md`、`evals/assets/README.md`）是 human docs→照搬 |
| 0.8 | noqa 無理由 | `bawan/market_data/mops/health_check.py:121,151` | 補rationale comment（其余 52 處已有） |
| 0.9 | msgpack 失敗静默 | `bawan/platform/serde.py:208-211 except Exception: pass` | 改 log at debug（保留 graceful fallback 到 json.dumps） |
| 0.10 | 註解缺口 | `bawan/research/__init__.py:155 register_tools`（唯一無註解的 domain register_tools）；`bawan/macro/sync.py:110,135,213,240` conn 參數；`bawan/platform/validation.py:91 on_call_tool` | 補齊型別註解，與其余 domain 签名一致 |
| 0.11 | `pd.infer_freq` Pandas4Warning | `bawan/platform/serde.py:75,125` | pandas 3.x 下修正用法（调查 infer_freq 新慣例；若無替代則局部 suppress＋理由） |

## Phase 1 — 護欄

| # | 項目 | 位置 | 修法 |
|---|---|---|---|
| 1.1 | 無效 import-linter 契約 | `pyproject.toml:110-114`，"Bawan backtest service and tools never import other domains" 的 `forbidden_modules = []` | **drift-guard 語意**（審查員 grimp 實測＋我 grep 核實）：forbidden 清單＝backtest **零 edge 的域**（market_data、portfolio、macro、research、research_loop、derivatives、briefing、factor、scheduler、evals、chips、analyst——以實作時 import-linter 實際跑為準）；**不 forbid technical/screening/platform**——backtest 對這三者的實際 imports 是刻意 seam（`service.py:82` TYPE_CHECKING→technical.price_adapter；`strategies/ml/feature_engineering.py:26`→technical.frame_indicators；`service_screener_bridge.py:38`→screening.types；`tools.py:67`、`config.py:25`→platform），且 import-linter 2.17 預設 `exclude_type_checking_imports=False`（TYPE_CHECKING import 也計算）——forbid 任一都會令契約 RED、違反零風險 constraint。以 comment 文件化三個 seam（house style 先例：screening 契約 "P3c R6: screens is deliberately NOT a source below…" comment）。邊界重構不入本案（那是設計變更、非清債） |

## Phase 2 — 錯誤統一（dict → ToolError）

**決定（builder 已定、使用者可修正）**：統一為 `ToolError`（`bawan/platform/decorators.py:23-51` 的 `@handle_api_errors` 路徑）。理由：FastMCP 慣用法（錯誤→`isError` CallToolResult）、既有多數（122:23）、「統一文化」正是本案目的。dict 形状是某套上游專案的文化殘留。

**TDD 順序**：
1. 先寫契約 spec：「所有 MCP tool 失敗路徑經 `@handle_api_errors` 拋 `ToolError`，client  sees `is_error=True`＋`查詢失敗: …`」＋逐工具族的錯誤形状測試（紅色）。
2. 遷移 23 檔案（每檔：加 decorator 或改 raise、刪 dict-return）：

| 檔案 | 備註 |
|---|---|
| `bawan/derivatives/options/tools.py:87,118,144,178,202` | 5 個 tool |
| `bawan/briefing/tools.py:65` | |
| `bawan/market_data/mops/health_check.py:276-281` | **唯一無 `handle_api_errors` 的 `@mcp.tool`** |
| `bawan/screening/tools.py`、`bawan/factor/tools.py` | |
| `bawan/portfolio/tools.py`、`tools_alerts.py`、`tools_risk.py`、`tools_journal.py` | 4 檔 |
| `bawan/scheduler/tools.py`、`bawan/research/tools.py`、`bawan/research_loop/tools.py` | |
| `bawan/backtest/tools.py`、`tools_ml.py`、`bawan/backtest/service_screener_bridge.py` | |
| `bawan/technical/talib_tools.py`、`ta_tools.py`、`resample_tools.py` | |
| `bawan/market_data/market/valuation_river.py`、`bawan/market_data/history/symbols.py`、`bawan/market_data/history/price_history.py` | 含 `get_price_history`/`get_price_history_batch` 的 `{"status":"error"}` return（`price_history.py:67,81`）——注意 batch 的 per-ticker 隔離契約（`status` 在 per-ticker 層）要保留語意、只改外層失敗形状 |
| `bawan/platform/scheduler.py` | |

3. 注意：`price_history.py` 的 batch per-ticker error 是**刻意的隔離設計**（docstring 明言）——迁移時把 per-ticker dict 保留為資料形状（非錯誤通道），top-level 失敗走 ToolError。
4. 全量測試＋錯誤形状測試轉綠。

## Phase 3 — 複雜度重構（行為保持）

| # | 項目 | 位置 | 修法 |
|---|---|---|---|
| 3.1 | `register_tools` 316 行＋15× connect/close boilerplate | `bawan/macro/tools.py:30` | 抽 `@contextmanager db_session()` helper（或 decorator），每個 tool 本體缩到只剩查詢；15 個 tool closures 拆為逐tool函数 |
| 3.2 | `generate_signals` 巢狀深度 14 | `bawan/backtest/strategies/signals.py:63` | 14-branch if/elif → dispatch dict 或逐策略 module；信号數學保持 |

護航：既有測試（backtest/macro 測試檔）必須全程綠；重構前補足缺口測試（先紅後綠）。次級深度项（`parser.py:50 parse_simple` depth 10、`macro/sync.py:135 sync_payloads` depth 9）**不在本案范围**（medium-low，可列後續）。

## Phase 4 — 型別＋警告

| # | 項目 | 位置 | 修法 |
|---|---|---|---|
| 4.1 | mypy 未配置 | `pyproject.toml`（無 `[tool.mypy]`；dev extras 只有 pytest/import-linter/ruff） | 加 mypy 依賴＋配置；**首批 scope：`bawan/platform/`＋`bawan/macro/`** strict-ish；修到 green 後再評估扩大 |
| 4.2 | SQLite URI SAWarning | `bawan/platform/db.py:248,293` fired by `_warn_sqlite_uri_params`（`db.py:171`） | 找出 runtime URL 何處帶 mode/cache 等 URI-only 參數而無 `uri=true`（config/.env/預設值），補 `uri=true` 或清參數；守衛本身不動（warn-not-raise 是刻意設計） |
| 4.3 | vectorbt Pandas4Warning（~1960/1969 個） | 上游 `vectorbt` 1.2.2 ×pandas 3.1.2 的 `inplace` 弃用 | 先查上游是否有修復版（upgrade vectorbt）；無解則 pytest `filterwarnings` 文件化 suppression（理由：上游未修、非我方代码、pinned extra） |
| 4.4 | 測試守衛 httpx 盲區 | `tests/conftest.py:16-27`（只 patch `requests.Session.request`） | 加 monkeypatch `httpx.Client.send`/`AsyncClient.send`（保留 autouse 契約） |

## Phase 5 — fetch 強健（月級失敗處理；diagnose-first）

**現象**：`market_data_get_price_history`（`PriceHistoryService.get_price_history`，`bawan/market_data/services/price_history.py:180`；provider=`PriceHistoryAdapter(api_client)` 於 `bawan/market_data/history/__init__.py:45` 注入）——30 天 range ✅、60 天+ ❌（"Incomplete price history refresh for 2330; cached snapshot preserved"，来自 `_validate_history` `services/price_history.py:135,148`）。

**根因（2026-12-30 審查員 code 驗證更正；原「節流中斷一次 fetch＋cooldown 未遵守」是錯的）**：
- fetch **已經按月 chunk**：`PriceHistoryAdapter.get_price_history`（`bawan/technical/price_adapter.py:88-92`）產生月清單逐一呼叫；內部實作（`bawan/market_data/services/price_series.py:3` docstring "one request per calendar month"、`:61-67` `_listed_month`）每曆月一請求。
- provider 路徑**已走 client cooldown**：每請求經 `client.fetch_json`（`bawan/sources/twse/stock_day.py:54`、`bawan/sources/tpex/trading_stock.py:60`）→ `_request` 強制 per-site throttle（`bawan/platform/api_client.py:51` REQUEST_INTERVAL=0.5s）＋斷路器（`:164-174` breaker.check open 时抛 UpstreamUnavailable；`:200` breaker.failure）。無 bypass。
- **真正缺口＝月級靜默失敗**：TWSE 回應 `stat != "OK"` 或空資料时 `stock_day_month` 回 `None`（`stock_day.py:61-62`）→該月零 K 線（`price_series.py:61-67` 回 `(None, [])`）→frame 缺 Required trading days→`_validate_history` 正確失败。節流/breaker 触发会**抛例外**（不同訊息），故觀察到的失敗＝月份靜默回空。缺口：失敗月無 retry/backoff，且「無資料」與「被節流」混為一談（未上市代號/無交易月 legitimately 回 non-OK；活躍股回空才可疑）。

**修法（diagnose-first）**：
1. **Probe 重現＋確認失敗模式**：mock（stat!=OK／空月／breaker open）＋live TWSE 實測（若可行），確認靜默空月機制、排除其他可能。**紅測試以 probe 確認的模式寫，不照原假設**——避免把錯誤機制編碼進測試。
2. 月失敗處理：失敗月 retry/backoff（尊重既有 breaker 狀態，不另建 rate-limit 機制）；區分「無資料」與「被節流」（不把 None 與空月混同）。
3. 若實測顯示 0.5s pacing 不足，調慢月請求間隔（實測決定）。
4. `_validate_history` 的 fail-loud＋cache-preserve 契約**保留**（那是好的設計，不動）。
5. 測試：mock TWSE 回應（成功／stat!=OK／空月／breaker open），覆盖月邊界、重試行為、快取保留。

## 交付與驗證

- 一條分支（自 `main`）、每階段一個 commit、commit message 標階段＋項目號。
- 每階段邊界跑：`.venv/bin/pytest -q`（PATH 含 `.venv/bin`）、`lint-imports`、`ruff check .`、`spwg verify`。
- 全部完成後：`spwg verify` 全綠（tests＋citations 791+＋drift 0）→ REVIEWING → FINISHING。
- 債務項目→spec 綁定走 `spwg-plan-with-specs`（每項一個或多個 EARS node，實作綁 spec_ids）。

## 留给 builder 的

- 階段內實作順序、每項的測試策略細節（先紅後綠的粒度）。
- mypy 配置的具體 strictness 旗標、首批 scope 的 err 清理策略。
- 月級 retry/backoff 參數（請求間隔、重試次數、退避上限）的實測決定——diagnose probe 後定。
- .md 搬遷後 spec citation 重錨的批次處理方式。
- vectorbt 检查upgrade 的具體版本調查。

## 已做的決定（builder 决定、列出让使用者過目）

1. 錯誤統一方向＝`ToolError`（非 dict）——FastMCP 慣法＋多數＋統一目的。
2. 新資料來源 provider 延後——清理中加新功能互相抵觸。
3. 次級深度项（parser.py、macro/sync.py）不入本案——范围控制。
4. vectorbt 处理顺序＝upgrade 優先、suppression 保底（文件化理由）。
5. mypy 首批 scope＝platform/＋macro/（核心、注釋最密）。
6. 一分支、每階段一 commit。
7. **Phase 5 根因更正**（builder-check 審查員 code 證據、我 independently grep 核實）：原「節流中斷一次 fetch＋cooldown 未遵守」是錯的——月度 chunk（`price_series.py:3`）與 client cooldown（`api_client.py:51,164-174`）已存在；真正缺口＝月級靜默失敗（`stock_day.py:61-62` stat!=OK/空→None→零 K 線→`_validate_history` 正確失败）。修法菜单改为 diagnose-first＋月失敗處理（retry/backoff、區分 no-data 與 throttled）。
8. **Phase 1.1 drift-guard 語意**：forbidden 清單排除 technical/screening/platform（backtest 的刻意 seam；TYPE_CHECKING import 也計算），只 forbid 零 edge 域；seam 以 comment 文件化（house style）；邊界重構不入本案（保零風險标签）。
9. **Phase 0.7 執行期資產例外**：`bawan-eval-client.md` 留 package 內（`agent_trace.py:177` 執行期讀取），實際搬遷 33 個；其余 evals .md 是 human docs 照搬。