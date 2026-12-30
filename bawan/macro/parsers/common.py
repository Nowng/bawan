"""Parser intermediate representation shared by all syncers."""
# twei port: verbatim from stock twei repo twei/twei/parsers/common.py @ 031701e (MIT © 2026 Nowng), except import prefix twei.* → bawan.macro.* (plan: stock/bawan/2026-12-17-bawan-twei-merge-plan.md §2).

from __future__ import annotations

from dataclasses import dataclass, field

# One observation row: (date_iso, 4-slot dims tuple, raw value text).
# raw is None when the source cell is a missing marker ("…", "-", …).
ObsRow = tuple[str, tuple[str | None, str | None, str | None, str | None], str | None]


@dataclass
class Series:
    """One normalized series extracted from a source payload.

    code: source-specific identifier (cbc dataset code, dataset id, column name…)
    name: human-readable (Chinese) name
    unit / frequency: best-effort metadata (raw strings from the source)
    dims: dimension names in column order (Cartesian product axes)
    obs: list of (date_iso, dims tuple, raw value string or None)
    """

    code: str
    name: str
    unit: str | None = None
    frequency: str | None = None
    dims: list[str] = field(default_factory=list)
    obs: list[ObsRow] = field(default_factory=list)


class ParseError(ValueError):
    """Raised when a payload violates the source's documented structure."""
