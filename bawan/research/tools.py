"""MCP tool registrations for research. Top layer: imports service and below.

**The phase's availability contract.** `service.py` imports `bawan.research.agents.graph`
(`langgraph`/`langchain_core`) at module top level, so importing `bawan.research.service`
requires the `[research]` extra. This module never does so
at module level -- `ResearchService` is referenced only under `TYPE_CHECKING` (`from __future__
import annotations` keeps the `configure(service: ResearchService)` hint a lazy string), mirroring
`maverick/backtesting/tools.py`'s guard for vectorbt/sklearn. `register()` probes for the extra via
`_research_extra_available()` (checks `langgraph`, the only extra-only package this domain's
runtime path actually imports -- P4e R8) and registers zero tools with one clear warning log when
it is missing -- the base install must boot with no traceback. Tests monkeypatch
`tools._research_extra_available` to simulate the extra's absence without needing to uninstall
anything, and run with no `importorskip` since this file itself never touches langgraph.

**Annotations.** `readOnlyHint=True`: none of the three tools persist anything server-side (they
call `ResearchService`, which only reads search results and an LLM response). `openWorldHint=
True`: every tool call reaches an external API (web search, and the configured BYOK LLM provider)
outside this server's own data -- disclosed explicitly because it is a genuine deviation from the
rest of this repo. `maverick/market_data/tools.py` (also externally-fetching, via yfinance) sets
NO `openWorldHint` at all on any of its tools, so there is no established convention to match; this
task's brief explicitly calls for `openWorldHint=True` here regardless, and research's dependency
on a live LLM call (not just a cached/rate-limited market data fetch) makes the "reaches outside
this server's own controlled dataset" signal more load-bearing for these three tools than for
market_data's. Not backfilled onto market_data (out of this task's scope; surgical-changes rule).

**Error handling.** Unexpected failures (unconfigured service, a `ResearchService` bug) raise;
`@handle_api_errors` maps them to fastmcp `ToolError`. A research-level failure
(configuration/timeout/agent error -- see `service.py`'s module docstring) comes back as a typed
`ResearchError` instead of raising (the service's declared contract) -- the sanctioned exception
to the T9 ToolError rule (spec `bawan.tech-debt.p2.tool-error-unification`): the tools merge it
into the payload with `"status": "error"`, preserving the typed fields (`error_type` and any
extras) for the client. On success, the typed envelope's own `model_dump(mode="json")` becomes the
payload with `"status": "success"` merged in (these envelopes already carry their own `success:
Literal[True]` field per `types.py`, so `"status"` and `"success"` both appear -- kept rather than
stripped, since `types.py`'s shape is frozen by Task 3 and every other domain's tools.py adds
`"status"` the same way).
"""
# P4a port: verbatim from maverick-mcp/maverick/research/tools.py (spec node bawan.research.tools).
# Import adaptations per docs/porting/p4-porting-contract.md §1; all other lines identical.

from __future__ import annotations

import importlib.util
import logging
from typing import TYPE_CHECKING, Any

from fastmcp import FastMCP

from bawan.platform.decorators import handle_api_errors

if TYPE_CHECKING:
    from bawan.research.service import ResearchService  # noqa: F401

__all__ = ["configure", "register"]

logger = logging.getLogger(__name__)

_ANNOTATIONS = {"read_only_hint": True, "open_world_hint": True}

_service: ResearchService | None = None


def _research_extra_available() -> bool:
    """Probe for the `[research]` extra (langgraph) without importing it."""
    return importlib.util.find_spec("langgraph") is not None


def configure(service: ResearchService) -> None:
    global _service
    _service = service


def _require_service() -> ResearchService:
    if _service is None:
        raise RuntimeError("research.tools: configure(service) was not called")
    return _service


@handle_api_errors()
async def research_run_comprehensive(
    query: str,
    persona: str | None = None,
    research_scope: str | None = None,
    max_sources: int | None = None,
    timeframe: str | None = None,
) -> dict[str, Any]:
    """Run comprehensive web-search-backed research on a financial topic.

    Args:
        query: Research query or topic.
        persona: Investor persona (conservative, moderate, aggressive, day_trader).
        research_scope: Research depth (basic, standard, comprehensive, exhaustive).
        max_sources: Maximum sources to analyze.
        timeframe: Time frame for search (1d, 1w, 1m, 3m).
    """
    service = _require_service()
    result = await service.run_comprehensive(
        query,
        persona=persona,
        research_scope=research_scope,
        max_sources=max_sources,
        timeframe=timeframe,
    )
    payload = result.model_dump(mode="json")
    payload["status"] = "success" if result.success else "error"
    return payload


@handle_api_errors()
async def research_analyze_company(
    symbol: str,
    include_competitive_analysis: bool = False,
    persona: str | None = None,
) -> dict[str, Any]:
    """Run comprehensive research on a specific company.

    Args:
        symbol: Stock ticker symbol.
        include_competitive_analysis: Include competitive-analysis focus areas.
        persona: Investor persona for analysis perspective.
    """
    service = _require_service()
    result = await service.analyze_company(
        symbol,
        include_competitive_analysis=include_competitive_analysis,
        persona=persona,
    )
    payload = result.model_dump(mode="json")
    payload["status"] = "success" if result.success else "error"
    return payload


@handle_api_errors()
async def research_analyze_sentiment(
    topic: str,
    timeframe: str | None = None,
    persona: str | None = None,
) -> dict[str, Any]:
    """Analyze market sentiment for a specific topic or sector.

    Args:
        topic: Topic for sentiment analysis.
        timeframe: Time frame for analysis.
        persona: Investor persona.
    """
    service = _require_service()
    result = await service.analyze_sentiment(
        topic, timeframe=timeframe, persona=persona
    )
    payload = result.model_dump(mode="json")
    payload["status"] = "success" if result.success else "error"
    return payload


_TOOLS = (
    research_run_comprehensive,
    research_analyze_company,
    research_analyze_sentiment,
)


def register(mcp: FastMCP) -> None:
    """Register all 3 `research_*` tools, or zero of them with one clear warning log if the
    `[research]` extra isn't installed. Never raises either way."""
    if not _research_extra_available():
        logger.warning(
            "research.tools: the '[research]' extra is not installed (langgraph "
            "missing); registering zero research tools. Install with "
            "`uv sync --extra research` to enable them."
        )
        return
    for fn in _TOOLS:
        mcp.tool(name=fn.__name__, annotations=_ANNOTATIONS)(fn)
