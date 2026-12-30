> **From the plan header.** Its Global Constraints bind this task. The
> rest is context for the whole plan, not work for this task: your
> requirements are the Task 1 section after the line of dashes.

# P1 路線：盤後分析四大功能實施計劃

日期：2026-12-24
狀態：待使用者 review

**For agentic workers:** 每個 task 獨立完成、獨立 commit；步驟是 checkbox 逐項執行；測試先行
（先寫失敗測試→跑確認失敗→實作→跑確認通過→commit）。遇到與本計劃不符的實況，停下來回報，
不要自行變更設計。

## Goal

新增四支 MCP 工具補「最後一公里」编排层，依序實作：

1. `options_compute_payoffs` — 期權組合到期損益（純 numpy、純函式）
2. `technical_detect_patterns` — K 線型態偵測（純 OHLC 規則、零依賴）
3. `post_market_briefing` — 盤後日報（编排 sources/* 結構化資料、失敗隔離）
4. `backtesting_from_screener` — 選股清單直接進回測＋aggregate 彙總

工具總數 267 → 271。

## Architecture

- **Task 1**：`bawan/derivatives/options/payoff.py`（純函式）＋ `tools.py` 加工具壳。
- **Task 2**：`bawan/technical/patterns.py`（純函式、吃 OHLCV DataFrame）＋ `ta_tools.py` 加工具壳。
- **Task 3**：新套件 `bawan/briefing/`（`service.py` 编排＋ `tools.py` 工具壳）；
  `platform/registry.py` 加 `SOURCE_TAGS["bawan.briefing"] = frozenset({"twse","tpex","tdcc","mops"})`。
- **Task 4**：`bawan/backtest/service_screener_bridge.py`（桥接函式）＋ `tools.py` 加工具壳。
- 每 task 同步：`tests/macro/test_tools_registration.py` 總數斷言 +1、`skills/bawan-mcp.md` 索引 +1。

## Tech Stack

Python 3.12、FastMCP（ToolRegistrar 模式）、pandas（technical 既有）、numpy（payoff 純算術）、
asyncio.to_thread（briefing best-effort 超時）、pytest（markers: offline/integration）、
ruff（line-length 100）、import-linter（13 契約）。

## Spec

- 設計文件：`docs/design/2026-12-24-p1-roadmap-design.md`（含 reviewer builder-check 9 題裁示，
  各節「裁示」段＋末節裁示清單表——**裁示是約束，不是建議**）
- wagui spec store：`.wagui/stores/bawan/`（Task 5 建 requirement/impl-note nodes，見下）
- 依賴的既有介面（已勘察確認）：
  - `bawan/derivatives/options/pricer.py`（純 numpy、vol>0 驗證——所以不做理論权利金推算）
  - `bawan/technical/price_adapter.py:54 PriceHistoryAdapter`（還原權息 adjusted bars seam）
  - `bawan/screening/service.py:123/137/177` get_bullish/get_bearish/get_by_criteria
  - `bawan/backtest/service.py:162 run_backtest`、`service_support.py:122 merge_parameters`
  - `bawan/platform/registry.py:62 SOURCE_TAGS`、`:92 source_tags`（無條目 raise LookupError）、
    `:246 register_all_tools`（對新 package fail-fast）
  - sources 層結構化函式（Task 3 用）：`sources/twse/t86.py:41 t86_flows(client, select_type="ALLBUT0999", date="")`、
    `sources/twse/mi_margn.py:90 margin_balances(client, date="")`、
    `sources/twse/twt93u.py:86 short_sale_lending_balances(client, date)`、
    `sources/twse/twtasu.py:47 short_lending_sales(client, date)`、
    `sources/twse/bfiauu.py:50 block_trades(client, date)`；
    指数快照：`market_data/market/indices.py` 的 `client.fetch_latest_market_data("/indicesReport/FRMSA", count=20)` 模式；
    注意/处置股：`market_data/trading/market.py:252/281` 的
    `client.fetch_data("/announcement/notetrans")`、`client.fetch_data("/announcement/notice")` 模式（raw fetch，
    **不包**现有 text 工具）；MOPS 重大訊息：`market_data/mops/major_news.py` 同款 raw fetch。

## Global Constraints

- **錯誤契約**：新工具函式回傳 `{"status": "error", "error": str}` dict，不 raise
  （maverick tool contract；`@handle_api_errors` 的 raise-ToolError 模式**不適用**於新工具）。
- **期權域純 numpy**：`payoff.py` 不得 import scipy/pricer 以外重依賴（roadmap §3c 裁決延伸）。
- **工具註冊**必須經 `ToolRegistrar`（`register_tools(registrar)` / 既有 `register()` 內挂 `fn.__name__` 模式）。
- **裁示 1**：premium 省略＝0（純內在價值），回傳標 `premium_source: "intrinsic"|"user"`；
  不做理論权利金推算。**裁示 6**：`underlying_price`＝TXO 期貨价；v1 强制所有 legs 同一 expiry。
- **裁示 3**：patterns 走 `PriceHistoryAdapter`（還原權息 adjusted）。
- **裁示 2/5/7/9（briefing）**：直接呼 sources/raw fetch，不包同步 text 工具；每 section 经
  `asyncio.to_thread`＋超時放棄（best-effort，docstring 明示）；未发布节＝
  `{"status":"success","data":null,"note":"not_yet_published"}` 不算 error；默认日＝最近交易日**不回退**；
  前三強僅上市（t86）；SOURCE_TAGS 新條目 `{twse,tpex,tdcc,mops}`。
- **裁示 4/8（screener bridge）**：snapshot 过期→warnings 不重跑；custom＝现有 `get_by_criteria`
  （bullish-only、4 欄位，docstring 明示）；strategy 預設 `"sma_cross"`；`strategy_params` 未知 key 回 error。
- **工具計數**：每 task 更新 `tests/macro/test_tools_registration.py` 斷言（267→268→269→270→271）
  與 `skills/bawan-mcp.md` 對應節索引。
- pytest 預設 `-m "not integration"`；ruff line-length 100；commit 前 `ruff check` 乾淨。
- **wagui 慣例（使用者指定）**：spec 寫入只經 store API（`wagui_wg_spec_*` 工具），**嚴禁直接編輯
  `specs/` 檔案**；規格與實作矛盾時→節轉 `under_review`＋event 記錄證據、task 標 blocked 回報使用者，
  **不得自行繞過**；impl-note 記實作位置（sources path/startLine/endLine）。
- 型態閾值/超時數值（builder 決定，落地值）：doji 实体/全距 ≤ 0.10；hammer 下影 ≥ 2×实体、
  上影 ≤ 实体；marubozu 实体/全距 ≥ 0.95；engulfing/harami 实体包含关系按正文；
  briefing 每 section 超時 20 秒（`asyncio.wait_for`）。
- commit message 風格跟隨 `git log --oneline -10` 現有慣例。

## Review Focus（reviewer 特別注意）

1. `payoff.py` 的 side/quantity 語義符號一致性（long call = +内在價值；short = −）與
   premium 扣減方向（買方付、賣方收，含 side）。
2. briefing 的失敗隔離：任何一節 exception/超時都不得冒泡到顶层；顶层恒 success。
3. briefing 各 section 的 raw fetch 必须走 `TWSEAPIClient`（throttle/cache 复用），不得裸 requests。
4. screener bridge 对 `ScreeningResult` 欄位的使用（symbol 命名空間 .TW/.TWO 传递正确）。
5. 工具計數斷言四處同步（registration test＋skills 索引×3 節）。
6. `payoff.py`/`patterns.py` 纯函数不碰 service/client（可单测、无 mock）。

---

## Task 1: options_compute_payoffs（期權組合到期損益）

**Files:**
- Create: `bawan/derivatives/options/payoff.py`、`tests/derivatives/options/test_payoff.py`
- Modify: `bawan/derivatives/options/tools.py`（加工具壳＋注册）、
  `tests/macro/test_tools_registration.py`（267→268）、`skills/bawan-mcp.md`（期權節 +1）
- Create: `tests/derivatives/options/test_payoff_contract.py`（注册名/错误契约）

**Interfaces:**
- Consumes: 無外部服務（純函式）；`tools.py` 既有 `configure()`/`register()` seam。
- Produces:
  - `payoff.compute_payoffs(legs: list[dict], underlying_price: float, price_grid: list[float] | None = None) -> dict`
    （同步純函式；回傳 `{"points":[{price,pnl}...], "breakevens":[float], "max_profit": float|None, "max_loss": float|None, "legs_normalized":[...], "premium_source": "intrinsic"|"user"}`；
    错误以 raise `ValueError`（工具壳负责转 dict——纯函数不吞错误语义））
  - leg dict 验证：`{type: "call"|"put", side: "long"|"short", strike: float, expiry: "YYYY-MM-DD", premium?: float, quantity?: int=1}`

**Steps:**

- [ ] 1. 寫失敗測試：合成组合解析解对照——covered call（正股+call）、protective put、straddle、
  bull spread 的到期損益与 max profit/loss/breakeven 手算值比對（浮点 tolerance 1e-9）；
  premium 省略→`premium_source=="intrinsic"`；混合 expiry→raise；未知 type/side→raise；
  grid 預設（strikes ±10% 展開）斷言。
- [ ] 2. `pytest tests/derivatives/options/test_payoff.py -x` 確認 FAIL。
- [ ] 3. 實作 `payoff.py`：numpy 向量化（np.maximum intrinsic、符號矩陣）；breakeven 相邻符号变化
  线性插值；max 在 grid 上扫描（未限定理论极值时回 None 仅当 grid 未覆盖——v1 直接回 grid 极值并在
  docstring 说明）。
- [ ] 4. `tools.py` 加工具 `options_compute_payoffs`：验 legs（非空 list、必填欄位）、单一 expiry、
  数值为正等；错误路径回 `{"status":"error","error":str}`；注册沿用 `fn.__name__` 模式；
  docstring 注明 TXO 期貨价基准（裁示 6）、现金交割、premium 语义（裁示 1）。
- [ ] 5. 寫失敗 contract 測試（注册名存在、错误回 dict 不 raise）→實作修正→PASS。
- [ ] 6. 更新 `test_tools_registration.py` 267→268、`skills/bawan-mcp.md` 期權節索引 +1；
  `pytest tests/macro/test_tools_registration.py -x` 綠。
- [ ] 7. `ruff check bawan/derivatives/options tests/derivatives/options`。
- [ ] 8. Commit：`feat(derivatives): options_compute_payoffs 期權組合到期損益工具`。

