---
id: bawan.macro.twei-merge.signal-governance-constraint
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: twei merge — 訊號治理：結構化證據＋旗標，非投資建議
sources:
  - path: bawan/macro/tools.py
    startLine: 181
    endLine: 394
    digest: sha256:07db09434fb94f7cad541bcf8a395e83643af5471ff21e19b7f8ade615a7824c
    certainty: static
  - path: skills/bawan-macro-analysis/SKILL.md
    startLine: 30
    endLine: 32
    digest: sha256:57c057795a67936cc58415b0056d9424d32ba3032d1be1f97831821d2ecf9743
    certainty: static
edges: []
review:
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan §2): governance constraint carried over
      verbatim from twei frozen spec."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-23
    by: sensei
    action: edit
    note: "needs-edit re-citation (owner decision A, 2026-12-23): dead source
      twei/specs/requirements/constraint.signal-governance.md:1-49 re-cited to
      the live governance statement in
      bawan-mcp/skills/bawan-macro-analysis.md:25-27 (structured evidence +
      signals flags, no buy/sell advice). Body kept as historical merge record."
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan §2): governance constraint carried over
      verbatim from twei frozen spec."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-23
    by: sensei
    action: edit
    note: "needs-edit re-citation (owner decision A, 2026-12-23): dead source
      twei/specs/requirements/constraint.signal-governance.md:1-49 re-cited to
      the live governance statement in
      bawan-mcp/skills/bawan-macro-analysis.md:25-27 (structured evidence +
      signals flags, no buy/sell advice). Body kept as historical merge record."
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

所有分析工具輸出 SHALL 為結構化證據＋signals 旗標（相位、信用、估值、情緒、全球環境旗標），SHALL NOT 輸出買賣建議（twei constraint.signal-governance）；移植後 server instructions 與 skills 文件 SHALL 維持此治理原則，供小模型遵循。