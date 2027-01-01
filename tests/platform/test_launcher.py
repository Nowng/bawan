"""Launcher contract: ``bin/bawan-mcp`` must expose the full documented catalog.

Regression guard for the 2027-01-01 drift finding: the launcher ran bare
``uv run`` (base deps only), so every extras-gated tool silently stayed
unregistered in pi-installed environments — 254 tools exposed against the
278 documented in ``skills/bawan/SKILL.md``. The launcher must request every
runtime extra whose tools belong to the documented catalog.

Design decision (2027-01-01, user-directed): enumerate the catalog extras
explicitly rather than ``--all-extras``, so the dev toolchain extra and the
OCR-heavy brokerflow extra (not part of the 278-tool catalog) stay opt-in and
the exposed surface matches the documentation exactly.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
LAUNCHER = REPO_ROOT / "bin" / "bawan-mcp"

# Extras whose tools are part of the documented 278-tool catalog
# (skills/bawan/SKILL.md). Dev tooling and brokerflow intentionally excluded.
CATALOG_EXTRAS = (
    "indicators",
    "portfolio-opt",
    "backtesting",
    "research",
    "scheduler",
)


def _launcher_text() -> str:
    assert LAUNCHER.is_file(), f"launcher missing: {LAUNCHER}"
    return LAUNCHER.read_text(encoding="utf-8")


def test_launcher_requests_every_catalog_extra() -> None:
    """Each catalog extra must appear as an explicit ``--extra`` flag."""
    text = _launcher_text()
    for extra in CATALOG_EXTRAS:
        assert f"--extra {extra}" in text, (
            f"bin/bawan-mcp must pass --extra {extra} so the {extra}-gated "
            "tools register (otherwise installed environments silently "
            "expose fewer tools than documented — 2027-01-01 drift)"
        )


def test_launcher_still_runs_the_platform_app() -> None:
    assert "python -m bawan.platform.app" in _launcher_text()


def test_launcher_does_not_pull_opt_in_extras() -> None:
    """Dev tooling and brokerflow stay opt-in (not part of the catalog)."""
    text = _launcher_text()
    assert "--extra dev" not in text
    assert "--extra brokerflow" not in text


@pytest.mark.parametrize("extra", CATALOG_EXTRAS)
def test_catalog_extra_exists_in_pyproject(extra: str) -> None:
    """Guard against typos / renames: every requested extra is declared."""
    data = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    extras = data["project"]["optional-dependencies"]
    assert extra in extras, f"pyproject declares no optional-dependencies.{extra}"
