# Pre-release 實機測試 Runbook（範本）

> 目的：每次 bawan 發版（版號推進）前，以**固定步驟＋固定工具**重跑同一套實機測試，
> 確保曝光面、工具行為、資料可靠度與文件宣稱一致。本文件是可重複執行的範本；
> 單輪的計畫與報告見「歷史記錄」一节。
>
> 首次完整套用：2027-01-01 field 輪（`docs/field-test-plan-2027-01-01.md`／
> `docs/field-test-report-2027-01-01.md`）；harness 改善落地於同日
> （`tests/field/run_field_smoke.py`，對應 BACKLOG §11 全數resolved）。

## 1. 何時執行

- 每次版號推進（`package.json` version bump）之前，**至少一輪完整測試**。
- 重大 defect fix 後、或上游來源（TWSE/TPO/cbc/MOPS/TAIFEX…）結構變更後，補跑 targeted 輪（`--tools` 過濾）。
- 日常 regression 不跑本 runbook（走 `uv run pytest`＋`spwg verify`）。

## 2. 前置準備

1. **測試對象**：以「實際安裝態」為準——`pi install git:github.com/Nowng/bawan`
   的 installed clone（`~/.pi/agent/git/github.com/Nowng/bawan`），或 dev tree 的
   launcher（`bin/bawan-mcp`）。兩者的曝光面必須一致（launcher extras 清單＝型錄 278）。
2. **環境**：Python 3.13＋uv（首呼會建 venv，屬預期行為）；測試端使用 dev tree 的
   `.venv/bin/python` 執行 harness。
3. **日期錨點**：選定「最新交易日」與「一個較早交易日」，全程固定（見步驟 3 的
   `--date`／`--date-alt`）。交易日以 TWSE 公布為準（避開週末／國定假日）。
4. **基準資料（T4 用）**：先從官方來源抓取對照值——
   - 加權指數收盤：TWSE 首頁／https://www.twse.com.tw/ （大盤指數）
   - 美元匯率：央行「銀行間間接匯率」日系列（cbc.gov.tw）
   - 景氣燈號：國發會綜合發展指標／景氣對策信號公布
5. **磁碟／頻率紀律**：live 呼叫間隔 ≥1.0s（harness 內建 sleep）；單輪約 15–25 分鐘。

## 3. Harness 操作型錄

Harness：`tests/field/run_field_smoke.py`（零依賴，stdlib only）。

```bash
# 完整輪（T0＋SETUP(選择性)＋T2 全量＋T3 probe＋T5 組裝）
.venv/bin/python tests/field/run_field_smoke.py \
  --server ~/.pi/agent/git/github.com/Nowng/bawan/bin/bawan-mcp \
  --skill-md ~/.pi/agent/git/github.com/Nowng/bawan/skills/bawan/SKILL.md \
  --out /tmp/field_test_$(date +%Y%m%d) \
  --date <最新交易日 YYYYMMDD> --date-alt <較早交易日 YYYYMMDD>

# 選項
#   --skip-t3            跳過邊界 probe（時間不足時）
#   --tools <regex,...>  只跑符合的工具（targeted 複驗／缺陷修復確認）
#   --allow-write        opt-in：SETUP 建立 throwaway watchlist（fieldtest-<ts>），
#                        有狀態工具不再 SKIP；**測試後必須清理**（見 §6 紀律）
#   --cwd <path>         server 工作目錄（預設自 --server 路徑推導）
```

產物（`--out` 目錄）：
- `results.jsonl`：逐筆 `{layer, category, tool, args, status, duration_s, snippet, error, note}`
- `summary.json`：計數、型錄 reconcile、日期錨點、fails 清單
- `run.log`：進度流（含 `[N/278] STATUS tool` 行）

## 4. 層級與判定規則

| 層 | 內容 | 判定 |
|---|---|---|
| T0 | 啟動 server、`initialize`、`tools/list`、`resources/list`；與 SKILL.md 型錄 reconcile | 曝光面必須＝型錄 278（missing=0, extra=0）；`serverInfo.version` 應為 bawan 自身版號 |
| SETUP | （`--allow-write` 才跑）建立 throwaway watchlist 供有狀態工具使用 | 失敗不阻塞，但記錄 |
| T2 | 每支曝光工具至少一次最小可行呼叫（schema 驅動）；日期型參數工具加測 explicit-date 變體（雙路徑） | PASS/WARN/FAIL/SKIP；SKIP 必須附理由 |
| T3 | 邊界／錯誤 probe（非法輸入、不存在 id、越界參數…約 25 筆）＋ liveness 檢查 | 錯誤應被「正確拒絕」；**上游失敗（403/429/timeout）標 WARN（inconclusive），不計 PASS 也不計 FAIL** |
| T5 | 組裝工具（post_market_briefing、portfolio_watchlist_brief、full_technical_analysis）＋ `read_my_holdings_resource` | 全 section 健康；payload 級錯誤即 FAIL |

狀態語義：
- **PASS**：呼叫成功且 payload 健康檢查通過。
- **WARN**：慢呼叫（>30s 預算）、空 content、上游 inconclusive、無錯誤但語義存疑。
- **FAIL**：`isError=True`，或 **payload 級缺陷**（harness `content_issue()`：
  `errors[]` 非空、`'NoneType' object has no attribute`、`status:"error"`、Traceback）
  ——假綠（isError=False 但內文報錯）一律判 FAIL。
- **SKIP**：參數無法安全合成（object/未知列舉）、write 工具唯讀紀律攔截——必附理由。

Write 守則：`WRITE_RE`＋`GENERIC_WRITE_RE` 列名的有狀態工具（watchlist/portfolio/
journal/alert/scheduler/research_loop 的寫入面）預設 SKIP；唯讀測試永不改寫入庫。

## 5. 執行步驟（每輪固定）

1. **錨定版本**：記錄 commit（`git rev-parse --short HEAD`）、`package.json` version、
   installed clone HEAD（若測安裝態）。寫進報告抬頭。
2. **安裝態同步**：`pi install git:github.com/Nowng/bawan`（或確認 installed clone 已
   fast-forward 到目標 commit）。
3. **執行完整輪**：照 §3 命令，填入本輪日期錨點，輸出到
   `/tmp/field_test_<YYYYMMDD>/`。
4. **T4 交叉驗證（手動，3–5 點）**：自 results.jsonl 取對應工具結果，與 §2.4 官方
   基準比對數值（指數收盤、匯率、燈號分數/顏色）。逐點記「一致／落後／不一致」。
5. **失敗 triage**：逐筆 FAIL/WARN 分類——
   - **外因**（上游 403/429/冷卻／資料尚未公布）→ 記入 BACKLOG 對應節，不阻塞發版；
   - **harness 缺陷**（參數合成錯誤、超時、分類錯誤）→ 修 harness，同輪重跑確認；
   - **真缺陷**（code/spec 問題）→ 記入 BACKLOG＋開 defect 條目（進 release plan）；
   - **假綠**（payload 級錯誤被 top-level success 掩盖）→ 真缺陷的一種，最高優先。
6. **記錄與清理**：報告存入 `docs/field-test-report-<YYYYMMDD>.md`；若有
   `--allow-write` 殘留資料（watchlist 等），**必須清除**並確認 store 乾淨。
7. **發版 Gate**：見 §7。

## 6. 紀律（不可違反）

- 預設唯讀：不得對 production store 做寫入；`--allow-write` 僅用於測試輪且測後清理。
- live 呼叫間隔 ≥1.0s；不對同一上游並發打請求（斷路器會冷卻，污染後續 probe）。
- 每筆呼叫必留 JSONL 記錄（含 args 與 snippet），報告只引用記錄、不憑記憶。
- 日期錨點與基準數值一經選定，同輪不得中途更換。

## 7. 發版 Gate（全過方可 bump version＋push）

- [ ] T0：曝光面＝型錄（278/278，missing=0, extra=0）；`serverInfo.version`＝bawan 版號
- [ ] T2：無「真缺陷／假綠」類 FAIL（外因與 harness 缺陷已歸類且不計入）
- [ ] T3：liveness 通過；probe 無「上游 inconclusive 堆積」（若上游持續阻擋，記錄並評估是否阻塞）
- [ ] T4：交叉驗證 3–5 點至少 2 點「一致」；不一致者必須能解釋（落後／口徑差異）
- [ ] T5：組裝工具全 section 健康
- [ ] `uv run pytest`（unit＋integration 可跑面）全綠；`spwg verify` 全綠
- [ ] 本輪發現全數入 BACKLOG（含 triage 分類）；defect 入 release plan

## 8. 報告模板

```markdown
# Field Test Report — <YYYY-MM-DD>（v<X.Y.Z> 預發）

- 錨點：commit <sha>／installed HEAD <sha>／日期錨點 <date>/<date-alt>
- 環境：Python 3.13＋uv；server <installed|dev>
## 總計
| 層 | PASS | WARN | FAIL | SKIP |
## T4 交叉驗證
| 對照點 | bawan 值 | 官方值 | 判定 |
## FAIL/WARN triage
| tool | 分類（外因/harness/真缺陷/假綠） | 處置 |
## 結論
發版 Gate 逐項勾選＋總結論。
```

## 9. 歷史記錄

- 2027-01-01：首輪完整測試（計畫 `field-test-plan-2027-01-01.md`、報告
  `field-test-report-2027-01-01.md`、發現彙整 `BACKLOG.md` §5–§12）。
  278 工具：PASS 254／FAIL 60／SKIP 32／WARN 7；FAIL triage＝外因 29＋harness 27＋
  真缺陷 4＋假綠 3（harness 改善後之重分類，明細見報告）。
- 本 runbook 落地輪（同日）：harness 六項改善（BACKLOG §11）＋write 守則＋
  payload 健康檢查＋T3 上游 WARN 分類＋`--date/--tools/--allow-write` CLI。
