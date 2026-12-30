---
id: bawan.macro.twei-merge.parsers
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: twei merge — 9 官方來源 parsers 原樣移植
sources:
  - path: bawan/macro/parsers/cbc.py
    startLine: 28
    endLine: 30
    digest: sha256:362cb6e0b2bac2c7ca7f17d596da09b3fcb07e2dad412a9221b378ebe178d85e
    certainty: static
  - path: bawan/macro/parsers/securities.py
    startLine: 30
    endLine: 36
    digest: sha256:0a35e631578caf442a4fcc66734587b9f3322fc888e288386c0008a2f96d76b5
    certainty: static
  - path: bawan/macro/parsers/ndc.py
    startLine: 27
    endLine: 55
    digest: sha256:a79ab789205b24485e669605d7aaa8b0143a0f5513f9d821d6e47beb1dc016ff
    certainty: static
  - path: bawan/macro/parsers/wide.py
    startLine: 27
    endLine: 29
    digest: sha256:c147b089278c22e0b5a9e2cbe90a21a9abbc1289338a9d668220c3ef2d4363a4
    certainty: static
  - path: bawan/macro/parsers/customs.py
    startLine: 19
    endLine: 47
    digest: sha256:2d6490e466a66fd755f64fee9527ce47a19f7688984b4033639e8a9759faa67c
    certainty: static
  - path: bawan/macro/parsers/bot.py
    startLine: 20
    endLine: 29
    digest: sha256:788d86057863ab185e114930b0c4c98cbdc7a778b2d792258ccf82bf36b702a2
    certainty: static
  - path: bawan/macro/parsers/mol.py
    startLine: 18
    endLine: 25
    digest: sha256:eadbd36710eeb8ff2cc701858a94b60da4db99bd929e907237ff6e0816c6a533
    certainty: static
  - path: bawan/macro/parsers/stocks.py
    startLine: 20
    endLine: 30
    digest: sha256:9e67ca66da81dc23d8875e3fb0d1a5b1a6e7be19bab26923f1d01160e3683368
    certainty: static
  - path: bawan/macro/parsers/common.py
    startLine: 10
    endLine: 27
    digest: sha256:2178cccbc527dab4d6d7487475bfeaaa060c6acf69d6883dc25b10a219081520
    certainty: static
edges: []
review:
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 2): framework-agnostic logic ported
      verbatim; zero new dependencies (httpx/pandas/mcp already in bawan
      pyproject)."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
---

WHEN 各官方來源原始載入被寫入快取 THEN 對應 parser（cbc/securities/ndc/wide/customs/bot/mol/stocks/common）SHALL 將其轉為統一指標 schema（code/name/unit/frequency/dims/value）；parsers 原樣移植至 bawan/macro/parsers/（僅改 import 前綴），移植後以 bawan venv（Python 3.13）測試為準（twei 原要求 ≥3.14，compileall 3.13 已實測通過）。