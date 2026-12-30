---
id: bawan.macro.twei-merge.storage-sync
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: twei merge — SQLite 三層快取與 per-source 同步隔離
sources:
  - path: bawan/macro/db.py
    startLine: 94
    endLine: 100
    digest: sha256:692c5f6400d825a51b9ee13a19efe92874ff84001dcdcdfcf252dde91d602a4b
    certainty: static
  - path: bawan/macro/sync.py
    startLine: 92
    endLine: 95
    digest: sha256:2575321fed4d77034533d03025ba082f36f36f9afcfc4af7629f1d0b44dcc55a
    certainty: static
  - path: bawan/macro/normalize.py
    startLine: 20
    endLine: 21
    digest: sha256:2291d2cca8c794c65815c7e162a7ea82c8acdffe18792f9e28b0bdcaf4ca1d60
    certainty: static
edges: []
review:
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 1 + Task 5): storage/sync layer ported
      verbatim (import prefix change only); 580MB DB not in git — fresh sync
      verifies merged behavior."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Rename ruling m15163: tool names in spec body updated to macro_ prefix
      (macro_sync etc.)."
---

WHEN 執行 bawan_twei_sync（或 CLI python -m bawan.macro.sync）THEN 系統 SHALL 將 7 官方來源（CBC 央行 API、NDC 國發會、主計處、金管會、財政部、集保、期交所/上市上櫃統計）擷取、正規化並寫入本地 SQLite（三層：raw payload／indicators／obs），任何單一來源失敗不影響其他來源；DB 路徑改由 env BAWAN_MACRO_DB 設定（不再硬編碼 repo 內 twei.db）；合併後以空 DB 全新 sync 與凍存 twei.db 抽樣比對驗證等價（用戶決定④）。