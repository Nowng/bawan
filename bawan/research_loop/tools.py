"""The four `research_loop_*` MCP tool functions (RD-Agent B1 port).

Write tools -- the ledger persists -- so they carry honest non-read-only
annotations (portfolio `tools.py`'s `_ADD_ANNOTATIONS` precedent) instead of
the registrar's default `READ_ONLY`. No `[backtesting]`-style extra gate:
the domain is pure SQLAlchemy + stdlib, so the tools always register.

Registration style mirrors `bawan/portfolio/tools_journal.py`: an own
`_ledger_service` global with a `configure`/`_require_ledger_service` pair;
errors surface via `@handle_api_errors` -- exceptions map to fastmcp
``ToolError``.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from bawan.research_loop.service import LedgerService

from bawan.platform.decorators import handle_api_errors
from bawan.platform.errors import InvalidArgument
from bawan.research_loop.service import LedgerService

#: write tools: not read-only, not destructive, not idempotent (the dedup
#: signature makes same-parameter creates collide, but that is a domain
#: rule, not idempotency semantics)
_WRITE_ANNOTATIONS = {
    "read_only_hint": False,
    "destructive_hint": False,
    "idempotent_hint": False,
}

_ledger_service: LedgerService | None = None


def configure(ledger_service: LedgerService | None) -> None:
    global _ledger_service
    _ledger_service = ledger_service


def _require_ledger_service() -> LedgerService:
    if _ledger_service is None:
        raise RuntimeError(
            "research_loop.tools: configure(service) was not called with a "
            "LedgerService"
        )
    return _ledger_service


@handle_api_errors()
async def research_loop_create_experiment(
    hypothesis: str,
    strategy: str,
    symbol: str,
    start_date: str = "",
    end_date: str = "",
    parameters: dict | None = None,
) -> dict[str, Any]:
    """Register a research experiment in the ledger.

    Dedup: the signature sha256(hypothesis|strategy|symbol|start|end|sorted
    params JSON) -- a collision returns {"duplicate": true, "existing_id"}
    and inserts nothing.
    """
    ledger_service = _require_ledger_service()
    result = await ledger_service.create(
        hypothesis,
        strategy,
        symbol,
        start_date=start_date,
        end_date=end_date,
        parameters=parameters,
    )
    return {"status": "success", **result}


@handle_api_errors()
async def research_loop_list_experiments(
    status: str = "",
    symbol: str = "",
    limit: int = 20,
) -> dict[str, Any]:
    """List ledger experiments, newest first, optionally filtered by status
    (proposed|running|completed|abandoned) and symbol."""
    ledger_service = _require_ledger_service()
    experiments = await ledger_service.list(
        status=status, symbol=symbol, limit=limit,
    )
    return {
        "status": "success",
        "experiments": experiments,
        "count": len(experiments),
    }


@handle_api_errors()
async def research_loop_update_experiment(
    experiment_id: int,
    status: str,
    notes: str = "",
) -> dict[str, Any]:
    """Move an experiment through the status lifecycle; `notes` is replaced
    when given."""
    ledger_service = _require_ledger_service()
    experiment = await ledger_service.update(experiment_id, status, notes)
    if experiment is None:
        raise InvalidArgument(f"experiment not found: {experiment_id}")
    return {"status": "success", "experiment": experiment}


@handle_api_errors()
async def research_loop_record_finding(
    experiment_id: int,
    kind: str,
    content: str,
    metrics: dict | None = None,
) -> dict[str, Any]:
    """Attach a finding to an experiment. `kind` is one of
    hypothesis_test|metric_observation|factor_evaluation|other; `metrics`
    carries the structured payload (e.g. {"ic": 0.03})."""
    ledger_service = _require_ledger_service()
    finding = await ledger_service.record_finding(
        experiment_id, kind, content, metrics,
    )
    if finding is None:
        raise InvalidArgument(f"experiment not found: {experiment_id}")
    return {"status": "success", "finding": finding}


def register(registrar: Any) -> None:
    """Attach the four ledger tools to `registrar` with write annotations."""
    for fn in (
        research_loop_create_experiment,
        research_loop_list_experiments,
        research_loop_update_experiment,
        research_loop_record_finding,
    ):
        registrar.tool(name=fn.__name__, annotations=_WRITE_ANNOTATIONS)(fn)
