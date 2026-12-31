---
id: bawan.brokerflow.wiring-layers
type: impl-note
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: Brokerflow Wiring and Layer Contracts
sources:
  - path: bawan/brokerflow/__init__.py
    startLine: 36
    endLine: 67
    digest: sha256:10813f95eb541167f76b0b63bf4be73ba2dcd62e01395b957fd7e635056ed3e4
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md（用戶核准；r1=05eea73）
  - at: 2026-12-31
    by: agent
    action: edit
    note: T2 實作——extra 加 beautifulsoup4>=4.12,<5（client 頂層 import bs4 解析 WebForms HTML；此前 bs4 僅 yfinance transitive，违反显式 declares 紀律）
---

THE BROKERFLOW PACKAGE SHALL be wired as follows: pyproject.toml declares optional extra brokerflow = ["ddddocr>=1.6,<2", "beautifulsoup4>=4.12,<5"] (onnxruntime, opencv and pillow arrive as ddddocr dependencies, linux wheels pulling opencv-python-headless; beautifulsoup4 is the client's HTML parser — previously only a transitive dependency of yfinance); importlinter gains a 14th contract "Bawan brokerflow layers are forward-only" with layers bawan.brokerflow.tools → service → store → types; bawan/brokerflow is a new top-level package auto-discovered by discover_tool_modules with zero registry changes; and bawan/brokerflow/__init__.py exposes register_tools(registrar, client=None) performing the availability check before delegating to .tools.register_tools, with service wiring following the lazy pattern of bawan/market_data/history/__init__.py (get_platform_settings → create_engine_from_settings → service → configure).