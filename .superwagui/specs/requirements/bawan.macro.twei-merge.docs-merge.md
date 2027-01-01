---
id: bawan.macro.twei-merge.docs-merge
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: twei merge — 文件與 skills 合併
sources:
  - path: docs/design/2026-12-17-bawan-twei-merge-plan.md
    startLine: 1
    endLine: 127
    digest: sha256:dd671503a5855d8d8824b13302ceab81ce63eb22ed0a38fac1fde7b4645da4a7
    certainty: static
  - path: skills/bawan/SKILL.md
    startLine: 6
    endLine: 2328
    digest: sha256:3632a0c14dec38baca5b0d671a14aebf67545674b1576b8f6d33a103df2bede5
    certainty: static
  - path: README.md
    startLine: 1
    endLine: 415
    digest: sha256:b9a2815db331a14cf5ed2e8738f4c155b4c3fe55f76bd1bb426316bb9740069c
    certainty: static
  - path: skills/bawan-macro-analysis/SKILL.md
    startLine: 6
    endLine: 219
    digest: sha256:c9a1affe1a64a05ede5b029bab9649d5edb86f9f5bfcfea2620ef8876655ca4c
    certainty: static
edges: []
review:
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 6): user requirement (3) — docs and
      skills must be merged correctly; tool-interface content goes into
      bawan-mcp.md category, analysis discipline into new playbook."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Source digests refreshed for renamed docs: bawan-mcp.md 1-1938 and
      README.md 1-260 (macro_ rename, m15163). plan.md + twei/skills sources
      unchanged (frozen)."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate post-merge edits: bawan-mcp.md
      1-1938→1-2107 (macro_ rename 772bd55 + Phase 1b TA-Lib/價格歷史 983264c),
      README.md 1-260→1-270 (same). Merge evidence content unchanged; plan.md +
      twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate §3A docs edits: bawan-mcp.md
      1-2107→1-2169 (factor 工具包 3 支、246 計數、索引 15 列、## 15 節), README.md
      1-270→1-271 (246 計數＋factor 分類列). Merge evidence content unchanged; plan.md
      + twei/skills sources frozen/verified."
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 6): user requirement (3) — docs and
      skills must be merged correctly; tool-interface content goes into
      bawan-mcp.md category, analysis discipline into new playbook."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Source digests refreshed for renamed docs: bawan-mcp.md 1-1938 and
      README.md 1-260 (macro_ rename, m15163). plan.md + twei/skills sources
      unchanged (frozen)."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate post-merge edits: bawan-mcp.md
      1-1938→1-2107 (macro_ rename 772bd55 + Phase 1b TA-Lib/價格歷史 983264c),
      README.md 1-260→1-270 (same). Merge evidence content unchanged; plan.md +
      twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate §3A docs edits: bawan-mcp.md
      1-2107→1-2169 (factor 工具包 3 支、246 計數、索引 15 列、## 15 節), README.md
      1-270→1-271 (246 計數＋factor 分類列). Merge evidence content unchanged; plan.md
      + twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate §3D docs edits: bawan-mcp.md
      1-2169→1-2210 (scheduler 4 支、250 計數、索引列 16、## 16 節), README.md 1-271→1-272
      (250 計數＋scheduler 分類列). Merge evidence content unchanged; plan.md +
      twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for §3D docs edits (scheduler 250 工具): bawan-mcp.md
      1-2169→1-2210、README.md 1-271→1-272。"
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for §3C docs edits (options 3 支、253 計數): bawan-mcp.md
      1-2210→1-2246（options_implied_volatility/options_greeks/options_iv_surface
      條目＋索引＋## 16 節 options 子段）、README.md 1-272（計數 250→253＋options 分類列）。Merge
      evidence content unchanged; plan.md + twei/skills sources
      frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for live-wrapper docs edit (options_iv_surface_live 21
      支 derivatives、254 計數): skills/bawan-mcp.md 1-2246→1-2256、README.md
      1-272（計數 253→254＋derivatives 20→21＋live 條目）。Merge evidence content
      unchanged; plan.md + twei/skills sources frozen/verified."
  - at: 2026-12-19
    by: agent
    action: edit
    note: "Digests refreshed for §3C weekly-contract docs edit: bawan-mcp.md
      1-2256（options_iv_surface_live 條目 contract token 格式＋provenance 多系列說明）;
      README.md unchanged (1-272 still ok). Merge evidence content unchanged;
      plan.md + twei/skills sources frozen/verified."
  - at: 2026-12-23
    by: sensei
    action: edit
    note: "needs-edit re-citation (owner decision A, 2026-12-23): dead sources
      twei/skills/twei.md:1-359 and twei/skills/taiwan-macro-analysis.md:1-206
      re-cited to the live adapted playbook
      bawan-mcp/skills/bawan-macro-analysis.md:1-214. (twei tree deleted
      2026-12-23; body kept as historical merge record.)"
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 6): user requirement (3) — docs and
      skills must be merged correctly; tool-interface content goes into
      bawan-mcp.md category, analysis discipline into new playbook."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Source digests refreshed for renamed docs: bawan-mcp.md 1-1938 and
      README.md 1-260 (macro_ rename, m15163). plan.md + twei/skills sources
      unchanged (frozen)."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate post-merge edits: bawan-mcp.md
      1-1938→1-2107 (macro_ rename 772bd55 + Phase 1b TA-Lib/價格歷史 983264c),
      README.md 1-260→1-270 (same). Merge evidence content unchanged; plan.md +
      twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate §3A docs edits: bawan-mcp.md
      1-2107→1-2169 (factor 工具包 3 支、246 計數、索引 15 列、## 15 節), README.md
      1-270→1-271 (246 計數＋factor 分類列). Merge evidence content unchanged; plan.md
      + twei/skills sources frozen/verified."
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 6): user requirement (3) — docs and
      skills must be merged correctly; tool-interface content goes into
      bawan-mcp.md category, analysis discipline into new playbook."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Source digests refreshed for renamed docs: bawan-mcp.md 1-1938 and
      README.md 1-260 (macro_ rename, m15163). plan.md + twei/skills sources
      unchanged (frozen)."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate post-merge edits: bawan-mcp.md
      1-1938→1-2107 (macro_ rename 772bd55 + Phase 1b TA-Lib/價格歷史 983264c),
      README.md 1-260→1-270 (same). Merge evidence content unchanged; plan.md +
      twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate §3A docs edits: bawan-mcp.md
      1-2107→1-2169 (factor 工具包 3 支、246 計數、索引 15 列、## 15 節), README.md
      1-270→1-271 (246 計數＋factor 分類列). Merge evidence content unchanged; plan.md
      + twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate §3D docs edits: bawan-mcp.md
      1-2169→1-2210 (scheduler 4 支、250 計數、索引列 16、## 16 節), README.md 1-271→1-272
      (250 計數＋scheduler 分類列). Merge evidence content unchanged; plan.md +
      twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for §3D docs edits (scheduler 250 工具): bawan-mcp.md
      1-2169→1-2210、README.md 1-271→1-272。"
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for §3C docs edits (options 3 支、253 計數): bawan-mcp.md
      1-2210→1-2246（options_implied_volatility/options_greeks/options_iv_surface
      條目＋索引＋## 16 節 options 子段）、README.md 1-272（計數 250→253＋options 分類列）。Merge
      evidence content unchanged; plan.md + twei/skills sources
      frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for live-wrapper docs edit (options_iv_surface_live 21
      支 derivatives、254 計數): skills/bawan-mcp.md 1-2246→1-2256、README.md
      1-272（計數 253→254＋derivatives 20→21＋live 條目）。Merge evidence content
      unchanged; plan.md + twei/skills sources frozen/verified."
  - at: 2026-12-19
    by: agent
    action: edit
    note: "Digests refreshed for §3C weekly-contract docs edit: bawan-mcp.md
      1-2256（options_iv_surface_live 條目 contract token 格式＋provenance 多系列說明）;
      README.md unchanged (1-272 still ok). Merge evidence content unchanged;
      plan.md + twei/skills sources frozen/verified."
  - at: 2026-12-23
    by: sensei
    action: edit
    note: "needs-edit re-citation (owner decision A, 2026-12-23): dead sources
      twei/skills/twei.md:1-359 and twei/skills/taiwan-macro-analysis.md:1-206
      re-cited to the live adapted playbook
      bawan-mcp/skills/bawan-macro-analysis.md:1-214. (twei tree deleted
      2026-12-23; body kept as historical merge record.)"
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
  - at: 2026-12-30
    by: agent
    action: edit
    note: "wagui→superwagui migration: citation paths stock/-relative (bawan-mcp/
      prefix) → repo-root-relative; README.md 1-279 digest re-anchored 161548cf→
      9a517973 (line 243 path bullet updated, range unchanged); other 3 sources
      digests unchanged"
  - at: 2026-12-31
    by: agent
    action: edit
    note: 重錨定：README 標題变更（用戶未提交）net +1 行，[1,285]→[1,286]，EARS 本文不變
  - at: 2027-01-01
    by: agent
    action: edit
    note: "README 對齊修復＋排版：§4 分類總覽表格→段落描述（標題 267→278、chips 當沖
      歸屬 market_data、Sharpe/術語統一、scheduler 示例提問修正）；§5 階段史單段落→編號
      清單；§3 探針指令實測列工具；§1 領域表 chips/screening/portfolio/market_data 行
      補齊。README 325→412 行，digest re-anchored 1ce26444→93a9faf8，EARS 本文不變"
  - at: 2027-01-01
    by: agent
    action: edit
    note: "README §5 階段史新增 item 14（pre-release 實機測試 runbook）＋檔案地圖補
      docs/pre-release-testing.md／docs/BACKLOG.md／docs/release-plan-v1.2.0.md 條目；
      README 412→415 行，[1,412]→[1,415]，digest re-anchored 93a9faf8→b9a2815d，
      EARS 本文不變"
---

合併後文件 SHALL 更新：README.md（資料來源＋7 官方統計源、安裝章節加 macro sync、工具計數 222→237、版權章節加 twei attribution「MIT © 2026 Nowng，凍存於 stock/twei」）；skills/bawan-mcp.md 新增「總經／金融統計（macro）」分類 15 支工具＋參數＋範例並更新索引計數；新 skills/bawan-macro-analysis.md（改編自 twei/skills/taiwan-macro-analysis.md，工具名換新命名，與 bawan-market-overview.md cross-ref 分工：macro＝總經位置、market-overview＝大盤技術/籌碼）；skills/bawan-market-overview.md Step 7 總經事件段引用 macro 工具。twei/skills/*.md 隨 repo 凍存、不搬入 bawan-mcp。