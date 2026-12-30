---
id: bawan.technical.service
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Technical Analysis Service
sources:
  - path: bawan/technical/service.py
    startLine: 248
    endLine: 274
    digest: sha256:4c4a4d69c5da4a179a73481ef0f18157a43ff0c0b7eefa8853b86ef288b7cba2
    certainty: static
  - path: bawan/technical/service.py
    startLine: 335
    endLine: 356
    digest: sha256:08c1bf9b263c943223250f5cad1f4bd58e6b467eb541cda58640ddb55586d94e
    certainty: static
  - path: bawan/technical/service.py
    startLine: 222
    endLine: 246
    digest: sha256:6f7491a80abdb9c275f7678c2b8347ecd4147bb28c26e7b48e06b53cd4db8db1
    certainty: static
  - path: bawan/technical/service.py
    startLine: 208
    endLine: 220
    digest: sha256:9757ecd58f5dcedf00a100f7a9e8e278c7ca5155f74346a9ecaf71fedbcc983b
    certainty: static
  - path: bawan/technical/service.py
    startLine: 276
    endLine: 300
    digest: sha256:13655920dd2b50039391941d7dc9cb12080db7718c7d0fded535d814e9baa131
    certainty: static
  - path: bawan/technical/service.py
    startLine: 312
    endLine: 321
    digest: sha256:d95dae8f73c837ad7b74bc5a3eed37e80c9f7e3b7f20b3b39350b5ba5f9d455c
    certainty: static
  - path: bawan/technical/service.py
    startLine: 302
    endLine: 310
    digest: sha256:acbd563923b90e222a27f81c7656f2b27803b3a6b8143f634aa1a2751dbdcd2b
    certainty: static
  - path: bawan/technical/service.py
    startLine: 323
    endLine: 331
    digest: sha256:4728f353785359bbe0a65ffc5f534aa91a432ed966b8e746b1ae75ea50914203
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
---

WHEN a Bollinger analysis is requested, THE TECHNICAL SERVICE SHALL apply optional period and std overrides to the settings, fetch the prepared frame under the analysis timeout, guard the Close and the three band columns (bb_mid, bb_upper, bb_lower), and return the BollingerAnalysis; WHEN a full technical analysis is requested, THE TECHNICAL SERVICE SHALL fetch the prepared frame under the analysis timeout, guard the Close and sma_long columns (which also guarantees Close is real before the non-optional current_price field is built), run every rubric (trend, RSI, MACD, stochastic, Bollinger, volume, levels, outlook), and return a FullTechnicalAnalysis carrying the upper-cased ticker, the rounded latest close, and analysis metadata; WHEN a MACD analysis is requested, THE TECHNICAL SERVICE SHALL apply optional fast, slow, and signal period overrides to the settings, fetch the prepared frame under the analysis timeout, guard the Close, macd, macd_signal, and macd_hist columns, and return the MACDAnalysis; WHEN an RSI analysis is requested for a ticker, THE TECHNICAL SERVICE SHALL apply the optional period override to the settings, fetch the indicator-prepared frame under the analysis timeout, guard the Close and rsi columns, and return the RSIAnalysis produced by the pure rubric; WHEN a stochastic analysis is requested, THE TECHNICAL SERVICE SHALL apply optional k, d, and smooth-k period overrides to the settings, fetch the prepared frame under the analysis timeout, guard the Close and the stoch_k and stoch_d columns, and return the StochasticAnalysis; WHEN support and resistance levels are requested, THE TECHNICAL SERVICE SHALL fetch the prepared frame under the analysis timeout and return the observed range levels computed over the caller's requested day range; WHEN a trend analysis is requested, THE TECHNICAL SERVICE SHALL fetch the prepared frame under the analysis timeout, guard the Close and sma_long columns so a resting 0 score built from missing data is never returned as if it were a real bearish reading, and return the TrendAnalysis; WHEN a volume analysis is requested, THE TECHNICAL SERVICE SHALL fetch the prepared frame under the analysis timeout, guard the Close and Volume columns, and return the VolumeAnalysis.

Derives from maverick.technical.service.get-bollinger, maverick.technical.service.get-full-analysis, maverick.technical.service.get-macd, maverick.technical.service.get-rsi, maverick.technical.service.get-stochastic, maverick.technical.service.get-support-resistance, maverick.technical.service.get-trend, maverick.technical.service.get-volume