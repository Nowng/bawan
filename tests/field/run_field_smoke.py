#!/usr/bin/env python3
"""Field-test harness — black-box MCP stdio test of an installed bawan server.

Layers (see docs/field-test-plan-2027-01-01.md; reusable runbook:
docs/pre-release-testing.md):
  T0  launch server, tools/list + resources/list, reconcile vs SKILL.md catalog
  SETUP  opt-in (--allow-write): throwaway watchlist for stateful tools
  T2  every exposed tool called at least once (schema-driven minimal args);
      date-parameter tools additionally called with an explicit date (dual path)
  T3  boundary / error probes (~25) on a sample, with liveness checks;
      upstream failures (403/429/...) classified WARN (inconclusive), not PASS
  T5  assembly tools + read_my_holdings_resource

Discipline: read-only by default (writes only under --allow-write); 1.0 s
sleep between live calls; every call recorded as JSONL {layer, category, tool,
args, status, duration_s, snippet, error, note}. Statuses: PASS / WARN / FAIL /
SKIP. classify() also runs a payload-level health check so isError=False but
corrupt payloads (false greens) surface as FAIL.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

SLEEP_LIVE = 1.0
SLEEP_PROBE = 0.5
INIT_TIMEOUT = 900.0          # first run: uv builds the venv + syncs extras
CALL_TIMEOUT = 120.0
SLOW_WARN_S = 60.0            # compute budget; above -> WARN (still PASS)
SNIPPET_CHARS = 300

DATE_DEFAULT = "20261230"     # newest known trading day at test time
DATE_ALT = "20261201"         # override per run via --date / --date-alt

UPSTREAM_RE = re.compile(
    r"429|403|rate.?limit|too many|冷卻|查詢失敗|upstream|timed?\s?out|"
    r"no response within|connection|connect|network|DNS|SSL|EOF", re.I)

# Write tools: persist state. Skipped under read-only discipline unless
# --allow-write (2027-01-01 smoke: watchlist_create fired accidentally once
# schema-driven arg synthesis made it resolvable — guard now explicit).
WRITE_RE = re.compile(
    r"portfolio_(add_position|remove_position|clear_portfolio"
    r"|journal_(add_trade|close_trade)"
    r"|price_alert_(add|remove)|risk_alert_acknowledge|risk_snapshot_save"
    r"|watchlist_(add|create|remove))"
    r"|backtesting_create_strategy_ensemble"
    r"|research_loop_(create|update)_experiment"
    r"|scheduler_(add_job|remove_job|run_now)", re.I)
GENERIC_WRITE_RE = re.compile(r"^(create|delete|update|remove|import|clear|reset|save)_", re.I)

CAT_RE = re.compile(r"^##\s+\d+\.\s+(.+?)（(\d+)\s*支）")
TOOL_RE = re.compile(r"^###\s+([A-Za-z0-9_]+)\s*$")


def parse_catalog(skill_md: Path):
    cats, cur = [], None
    for line in skill_md.read_text(encoding="utf-8").splitlines():
        m = CAT_RE.match(line)
        if m:
            cur = (m.group(1).strip(), [])
            cats.append(cur)
            continue
        m = TOOL_RE.match(line)
        if m and cur is not None:
            cur[1].append(m.group(1))
    flat = {t for _, tools in cats for t in tools}
    return cats, flat


class McpError(RuntimeError):
    pass


class McpClient:
    def __init__(self, server_cmd, cwd: Path, stderr_log: Path):
        self._id = 0
        self.proc = subprocess.Popen(
            server_cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=stderr_log.open("w"), cwd=str(cwd),
            env=os.environ.copy(), text=True, bufsize=1)

    def _send(self, obj: dict) -> None:
        self.proc.stdin.write(json.dumps(obj, ensure_ascii=False) + "\n")
        self.proc.stdin.flush()

    def _read_line(self, timeout: float):
        import selectors
        sel = selectors.DefaultSelector()
        sel.register(self.proc.stdout, selectors.EVENT_READ)
        try:
            if not sel.select(timeout):
                raise TimeoutError(f"no response within {timeout}s")
            line = self.proc.stdout.readline()
            if not line:
                raise McpError("server closed stdout")
            return line
        finally:
            sel.close()

    def request(self, method: str, params, timeout: float = 60.0):
        self._id += 1
        rid = self._id
        self._send({"jsonrpc": "2.0", "id": rid, "method": method,
                    "params": params or {}})
        deadline = time.monotonic() + timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f"{method}: timeout after {timeout}s")
            line = self._read_line(min(remaining, 30.0)).strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            if msg.get("id") == rid and ("result" in msg or "error" in msg):
                if "error" in msg:
                    raise McpError(json.dumps(msg["error"], ensure_ascii=False))
                return msg["result"]
            if "id" in msg and "method" in msg:
                self._send({"jsonrpc": "2.0", "id": msg["id"], "error":
                            {"code": -32601,
                             "message": "client supports no requests"}})

    def notify(self, method: str, params=None) -> None:
        self._send({"jsonrpc": "2.0", "method": method, "params": params or {}})

    def initialize(self):
        res = self.request("initialize", {
            "protocolVersion": "2024-11-05", "capabilities": {},
            "clientInfo": {"name": "bawan-field-test", "version": "0.1"},
        }, timeout=INIT_TIMEOUT)
        self.notify("notifications/initialized")
        return res

    def list_tools(self):
        tools, cursor = [], None
        while True:
            res = self.request("tools/list", {"cursor": cursor} if cursor else {})
            tools.extend(res.get("tools", []))
            cursor = res.get("nextCursor")
            if not cursor:
                return tools

    def list_resources(self):
        return self.request("resources/list", {}).get("resources", [])

    def call_tool(self, name: str, args: dict):
        return self.request("tools/call", {"name": name, "arguments": args},
                            timeout=CALL_TIMEOUT)

    def read_resource(self, uri: str):
        return self.request("resources/read", {"uri": uri})

    def close(self):
        try:
            self.proc.stdin.close()
        except Exception:
            pass
        try:
            self.proc.wait(timeout=10)
        except Exception:
            self.proc.kill()


def _build_name_patterns():
    """(rebuilt in main() so --date/--date-alt take effect)."""
    return [
        (re.compile(r"stock|symbol|securities|tid|seid|code|^id$", re.I), "2330"),
        (re.compile(r"ticker", re.I), "2330"),
        (re.compile(r"^name$", re.I), "field-test"),
        (re.compile(r"query|keyword|topic|search", re.I), "台積電"),
        (re.compile(r"start.*(date|day)|begin", re.I), DATE_ALT),
        (re.compile(r"(end|to).*(date|day)", re.I), DATE_DEFAULT),
        (re.compile(r"date|day|rocdate|trade", re.I), DATE_DEFAULT),
        (re.compile(r"expiry|expire", re.I), DATE_DEFAULT),
        (re.compile(r"month", re.I), "202612"),
        (re.compile(r"year", re.I), "2026"),
    ]


NAME_PATTERNS = _build_name_patterns()

EXAMPLE_RE = re.compile(r"[\"'（(]([A-Za-z0-9_\-]{3,12})[\"'）)]")


def _example_from_desc(desc: str):
    if not desc:
        return None
    m = re.search(r"(20\d{2})[01]?[0-3]\d", desc)
    if m:
        return m.group(0)
    m = EXAMPLE_RE.search(desc)
    if m and re.fullmatch(r"\d{4,6}", m.group(1)):
        return m.group(1)
    return None


def _array_element(ps: dict, pname: str, desc: str):
    """Synthesize one example element for a string-array param (schema-driven).

    Returns None when the element type/example is unknown (object arrays, bare
    numbers) — the caller then SKIPs honestly instead of firing a call with an
    empty list that the server rejects (2027-01-01 field round: 12 false FAILs).
    """
    items = ps.get("items") or {}
    itype = items.get("type") or "string"
    if isinstance(itype, list):
        itype = itype[0]
    if itype != "string":
        return None
    if items.get("enum"):
        return items["enum"][0]
    for rx, v in NAME_PATTERNS:
        if rx.search(pname):
            return v
    return _example_from_desc(items.get("description", "") or desc)


def build_args(schema: dict, overrides):
    """-> (args | None, skip_reason | None). Minimal viable call: required only."""
    args = dict(overrides or {})
    props = schema.get("properties", {}) or {}
    for pname in schema.get("required", []) or []:
        if pname in args:
            continue
        ps = props.get(pname, {}) or {}
        desc = ps.get("description", "") or ""
        ptype = ps.get("type") or "string"
        if isinstance(ptype, list):
            ptype = ptype[0]
        val = ps.get("default")
        if val is None:
            for rx, v in NAME_PATTERNS:
                if rx.search(pname):
                    val = v
                    break
        if val is None and ptype == "string":
            val = ps["enum"][0] if ps.get("enum") else _example_from_desc(desc)
        if val is None:
            if ptype in ("integer", "number"):
                val = ps.get("minimum", 1 if ptype == "integer" else 1.0)
            elif ptype == "boolean":
                val = False
            elif ptype == "array":
                elem = _array_element(ps, pname, desc)
                if elem is None:
                    return None, (f"required param '{pname}' is an array whose "
                                  f"element example is unknown — override/pre-setup needed")
                val = [elem]
            elif ptype == "object":
                return None, (f"required param '{pname}' is an object — cannot "
                              f"synthesize domain data (override/pre-setup needed)")
        if val is None:
            return None, f"required param '{pname}' unfilled (type={ptype})"
        args[pname] = val
    for pname, pval in list(args.items()):
        ps = props.get(pname, {}) or {}
        if ps.get("enum") and pval not in ps["enum"]:
            args[pname] = ps["enum"][0]
    return args, None


def has_date_param(schema: dict) -> bool:
    props = schema.get("properties", {}) or {}
    return any(re.search(r"date|day", p, re.I) for p in props)


class Recorder:
    def __init__(self, out_dir: Path):
        self.fh = (out_dir / "results.jsonl").open("w", encoding="utf-8")
        self.rows: list[dict] = []

    def log(self, **kw):
        row = {"ts": time.strftime("%H:%M:%S"), **kw}
        self.rows.append(row)
        self.fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        self.fh.flush()

    def progress(self, msg: str):
        print(msg, flush=True)

    def close(self):
        self.fh.close()


def snippet_of(result: dict) -> str:
    try:
        texts = [c.get("text", "") for c in result.get("content", [])
                 if c.get("type") == "text"]
        return " ".join(texts)[:SNIPPET_CHARS]
    except Exception:
        return ""


PAYLOAD_ERROR_RES = [
    (re.compile(r'"errors"\s*:\s*\[\s*[^\]\s}]', re.I), "payload errors[] non-empty"),
    (re.compile(r"'NoneType' object has no attribute"), "NoneType attribute error"),
    (re.compile(r'"status"\s*:\s*"error"'), 'payload status="error"'),
    (re.compile(r"Traceback \(most recent call last\)"), "python traceback in payload"),
]


def content_issue(text: str):
    """Payload-level health check: catches false greens (isError=False but the
    JSON body carries section-level failures — 2027-01-01 round: post_market_
    briefing, macro_business_cycle)."""
    for rx, label in PAYLOAD_ERROR_RES:
        if rx.search(text or ""):
            return label
    return None


def classify(result: dict, duration: float):
    """-> (status, note)."""
    text = " ".join(c.get("text", "") for c in result.get("content", [])
                    if c.get("type") == "text")
    if result.get("isError"):
        return "FAIL", "isError"
    issue = content_issue(text)
    if issue:
        return "FAIL", f"payload-level defect: {issue}"
    if duration > SLOW_WARN_S:
        return "WARN", f"slow call ({duration}s > {SLOW_WARN_S}s budget)"
    if not result.get("content"):
        return "WARN", "empty content"
    return "PASS", None


def pre_setup(client, exposed: dict, rec, allow_write: bool) -> dict:
    """Best-effort stateful pre-setup (opt-in --allow-write).

    Creates a throwaway watchlist so watchlist-dependent tools receive a real
    id. Portfolio/journal domain data is NOT synthesized — those tools stay
    SKIP unless overrides are supplied (template: stateful tools section).
    """
    ov: dict = {}
    if not allow_write or "portfolio_watchlist_create" not in exposed:
        return ov
    name = f"fieldtest-{time.strftime('%Y%m%d%H%M%S')}"
    try:
        t = time.monotonic()
        res = client.call_tool("portfolio_watchlist_create", {"name": name})
        d = round(time.monotonic() - t, 1)
        text = snippet_of(res)
        m = re.search(r'"(?:watchlist_)?id"\s*:\s*"?([A-Za-z0-9_\-]+)"?', text)
        if res.get("isError"):
            rec.log(layer="SETUP", tool="portfolio_watchlist_create",
                    status="FAIL", duration_s=d, snippet=text, error="isError")
        elif m:
            ov["watchlist_id"] = m.group(1)
            ov["watchlist_name"] = name
            rec.log(layer="SETUP", tool="portfolio_watchlist_create",
                    status="PASS", duration_s=d, snippet=text)
            rec.progress(f"[SETUP] watchlist created id={m.group(1)}")
        else:
            rec.log(layer="SETUP", tool="portfolio_watchlist_create",
                    status="WARN", duration_s=d, snippet=text,
                    error="id not parseable from response")
    except Exception as e:
        rec.log(layer="SETUP", tool="portfolio_watchlist_create",
                status="FAIL", error=str(e)[:200])
    return ov


def main():
    global DATE_DEFAULT, DATE_ALT, NAME_PATTERNS
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True)
    ap.add_argument("--skill-md", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--skip-t3", action="store_true")
    ap.add_argument("--date", default=DATE_DEFAULT,
                    help="newest trading day at test time (end_date/date fill)")
    ap.add_argument("--date-alt", default=DATE_ALT,
                    help="older trading day (start_date fill)")
    ap.add_argument("--cwd", default=None,
                    help="server cwd (default: derived from --server path)")
    ap.add_argument("--allow-write", action="store_true",
                    help="opt-in: SETUP creates a throwaway watchlist; confirm=True injected")
    ap.add_argument("--tools", default="",
                    help="comma-separated regex filter: only matching tools (targeted re-runs)")
    args = ap.parse_args()

    DATE_DEFAULT, DATE_ALT = args.date, args.date_alt
    NAME_PATTERNS = _build_name_patterns()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    rec = Recorder(out_dir)
    server_path = Path(args.server).expanduser()
    cwd = Path(args.cwd) if args.cwd else server_path.parent.parent

    t0 = time.monotonic()
    rec.progress(f"[T0] launching {server_path} (first run builds venv)")
    client = McpClient([str(server_path)], cwd, out_dir / "server.stderr.log")
    try:
        init = client.initialize()
    except Exception as e:
        rec.log(layer="T0", tool="<initialize>", status="FAIL", error=str(e),
                duration_s=round(time.monotonic() - t0, 1))
        rec.progress(f"[T0] FAIL initialize: {e}")
        rec.close()
        sys.exit(1)
    launch_s = round(time.monotonic() - t0, 1)
    rec.log(layer="T0", tool="<initialize>", status="PASS", duration_s=launch_s,
            snippet=json.dumps(init.get("serverInfo", {}), ensure_ascii=False))
    rec.progress(f"[T0] initialize ok in {launch_s}s: {init.get('serverInfo')}")

    tools = client.list_tools()
    exposed = {t["name"]: t for t in tools}
    resources = client.list_resources()
    res_names = [r.get("name") or str(r.get("uri")) for r in resources]

    cats, catalog = parse_catalog(Path(args.skill_md).expanduser())
    missing = sorted(catalog - set(exposed))
    extra = sorted(set(exposed) - catalog)
    rec.log(layer="T0", tool="<reconcile>",
            status="PASS" if not missing and not extra else "WARN",
            args={"exposed": len(exposed), "catalog": len(catalog)},
            snippet=json.dumps({"missing_from_exposure": missing,
                                "extra_exposed": extra}, ensure_ascii=False))
    rec.progress(f"[T0] exposed={len(exposed)} catalog={len(catalog)} "
                 f"missing={len(missing)} extra={len(extra)} resources={res_names}")

    holdings_uri = None
    for r in resources:
        if "holdings" in (str(r.get("name", "")) + str(r.get("uri", ""))):
            holdings_uri = r.get("uri")
            break
    if holdings_uri:
        try:
            t = time.monotonic()
            rres = client.read_resource(holdings_uri)
            rec.log(layer="T5", tool="read_my_holdings_resource", status="PASS",
                    duration_s=round(time.monotonic() - t, 1),
                    snippet=snippet_of(rres) or json.dumps(rres, ensure_ascii=False)[:SNIPPET_CHARS])
            rec.progress("[T5] read_my_holdings_resource PASS")
        except Exception as e:
            rec.log(layer="T5", tool="read_my_holdings_resource", status="FAIL",
                    error=str(e))
            rec.progress(f"[T5] read_my_holdings_resource FAIL: {e}")
    else:
        rec.log(layer="T0", tool="read_my_holdings_resource", status="SKIP",
                error="resource not exposed in resources/list")

    cat_of = {t: c for c, ts in cats for t in ts}
    overrides = {"post_market_briefing": {}, "portfolio_watchlist_brief": {},
                 "technical_get_full_technical_analysis": {}}
    setup_ov = pre_setup(client, exposed, rec, args.allow_write)
    tool_filter = None
    if args.tools:
        pats = [re.compile(p.strip(), re.I) for p in args.tools.split(",") if p.strip()]
        tool_filter = lambda n: any(p.search(n) for p in pats)
    n_pass = n_warn = n_fail = n_skip = 0
    for i, tool in enumerate(tools, 1):
        name = tool["name"]
        if tool_filter and not tool_filter(name):
            continue
        schema = tool.get("inputSchema", {}) or {}
        layer = "T5" if name in overrides else "T2"
        if not args.allow_write and (WRITE_RE.search(name)
                                     or GENERIC_WRITE_RE.match(name)):
            n_skip += 1
            rec.log(layer=layer, category=cat_of.get(name, "?"), tool=name,
                    status="SKIP",
                    error="write tool — read-only discipline "
                          "(re-run with --allow-write to exercise)")
            rec.progress(f"[{i}/{len(tools)}] SKIP {name}: write tool "
                         f"(read-only discipline)")
            continue
        base_ov = dict(overrides.get(name) or {})
        props = schema.get("properties", {}) or {}
        for kp in ("watchlist_id", "watchlist_name"):
            if kp in props and kp in setup_ov and kp not in base_ov:
                base_ov[kp] = setup_ov[kp]
        if args.allow_write and "confirm" in props and "confirm" not in base_ov:
            base_ov["confirm"] = True
        a, reason = build_args(schema, base_ov)
        if a is None:
            n_skip += 1
            rec.log(layer=layer, category=cat_of.get(name, "?"), tool=name,
                    status="SKIP", error=reason)
            rec.progress(f"[{i}/{len(tools)}] SKIP {name}: {reason}")
            continue
        try:
            t = time.monotonic()
            res = client.call_tool(name, a)
            d = round(time.monotonic() - t, 1)
            st, note = classify(res, d)
            rec.log(layer=layer, category=cat_of.get(name, "?"), tool=name,
                    args=a, status=st, duration_s=d, snippet=snippet_of(res),
                    error=note)
            n_pass += st == "PASS"
            n_warn += st == "WARN"
            n_fail += st == "FAIL"
            rec.progress(f"[{i}/{len(tools)}] {st} {name} ({d}s)")
        except Exception as e:
            n_fail += 1
            rec.log(layer=layer, category=cat_of.get(name, "?"), tool=name,
                    args=a, status="FAIL", error=str(e)[:400])
            rec.progress(f"[{i}/{len(tools)}] FAIL {name}: {str(e)[:120]}")
        if has_date_param(schema) and name not in overrides:
            a2 = dict(a)
            filled = False
            for pname in (schema.get("properties", {}) or {}):
                if re.search(r"^(start_)?date$|trade_date|^date$", pname, re.I):
                    a2[pname] = DATE_DEFAULT
                    filled = True
            if filled and a2 != a:
                time.sleep(SLEEP_PROBE)
                try:
                    t = time.monotonic()
                    res2 = client.call_tool(name, a2)
                    d2 = round(time.monotonic() - t, 1)
                    st2, note2 = classify(res2, d2)
                    rec.log(layer="T2", category=cat_of.get(name, "?"),
                            tool=name, args=a2, status=st2, duration_s=d2,
                            snippet=snippet_of(res2), error=note2,
                            note="explicit-date variant")
                    rec.progress(f"[{i}/{len(tools)}] {st2} {name} (date variant, {d2}s)")
                except Exception as e:
                    rec.log(layer="T2", category=cat_of.get(name, "?"), tool=name,
                            args=a2, status="FAIL", error=str(e)[:400],
                            note="explicit-date variant")
        time.sleep(SLEEP_LIVE)

    rec.progress(f"[T2] done: pass={n_pass} warn={n_warn} fail={n_fail} skip={n_skip}")

    if not args.skip_t3:
        rec.progress("[T3] boundary probes")

        def alive() -> bool:
            try:
                client.list_tools()
                return True
            except Exception as e:
                rec.log(layer="T3", tool="<liveness>", status="FAIL",
                        error=str(e)[:200])
                return False

        probes = [("unknown_tool", "get_no_such_tool_xyz", {})]
        for qn in [n for n in exposed if re.search(
                r"quote|price|stock_info|intraday", n, re.I)][:5]:
            probes.append(("invalid_code", qn,
                           {"stock_id": "9999A", "id": "9999A",
                            "symbol": "9999A", "code": "9999A"}))
        for dn in [n for n, t in exposed.items()
                   if has_date_param(t.get("inputSchema", {}) or {})][:3]:
            probes.append(("reversed_range", dn,
                           {"start_date": DATE_DEFAULT, "end_date": DATE_ALT,
                            "date": DATE_DEFAULT}))
        for ln in [n for n, t in exposed.items() if "limit" in
                   (t.get("inputSchema", {}).get("properties", {}) or {})][:3]:
            probes.append(("limit_zero", ln, {"limit": 0}))
            probes.append(("limit_huge", ln, {"limit": 999999}))
        for rn in [n for n, t in exposed.items()
                   if (t.get("inputSchema", {}).get("required") or [])][:3]:
            probes.append(("missing_required", rn, {}))
        for en in [n for n, t in exposed.items() if any(
                (p or {}).get("enum") for p in
                (t.get("inputSchema", {}).get("properties", {}) or {}).values())][:2]:
            probes.append(("bad_enum", en,
                           {"category": "not_a_valid_choice",
                            "table": "not_a_valid_choice",
                            "period": "not_a_valid_choice"}))

        for kind, tool_name, extra_args in probes:
            if tool_name in exposed:
                a, _ = build_args(exposed[tool_name].get("inputSchema", {}) or {},
                                  extra_args)
                if a is None:
                    a = extra_args
            else:
                a = extra_args
            try:
                t = time.monotonic()
                res = client.call_tool(tool_name, a)
                d = round(time.monotonic() - t, 1)
                is_err = bool(res.get("isError"))
                err_text = snippet_of(res) if is_err else ""
                if is_err and UPSTREAM_RE.search(err_text):
                    st, nt = "WARN", ("upstream failure — probe inconclusive "
                                      "(external factor, not input validation)")
                elif is_err:
                    st, nt = "PASS", "informational error (expected)"
                else:
                    st, nt = "WARN", "no error raised — check semantics"
                rec.log(layer="T3", probe=kind, tool=tool_name, args=a,
                        status=st, duration_s=d, snippet=snippet_of(res),
                        error=err_text[:200] if is_err else None, note=nt)
            except McpError as e:
                msg = str(e)
                if UPSTREAM_RE.search(msg):
                    st, nt = "WARN", "upstream failure — probe inconclusive"
                else:
                    st, nt = "PASS", "JSON-RPC error (expected for bad input)"
                rec.log(layer="T3", probe=kind, tool=tool_name, args=a,
                        status=st, error=msg[:300], note=nt)
            except Exception as e:
                rec.log(layer="T3", probe=kind, tool=tool_name, args=a,
                        status="FAIL", error=str(e)[:300])
            if not alive():
                rec.progress("[T3] SERVER DEAD after probe; aborting T3")
                break
            time.sleep(SLEEP_PROBE)

    by_status: dict[str, int] = {}
    by_layer: dict[str, dict] = {}
    fails = []
    for r in rec.rows:
        by_status[r["status"]] = by_status.get(r["status"], 0) + 1
        L = by_layer.setdefault(r["layer"],
                                {"PASS": 0, "WARN": 0, "FAIL": 0, "SKIP": 0})
        L[r["status"]] = L.get(r["status"], 0) + 1
        if r["status"] == "FAIL":
            fails.append(f"{r.get('layer')}:{r.get('tool')}:{str(r.get('error'))[:80]}")
    summary = {
        "exposed_tools": len(exposed), "catalog_tools": len(catalog),
        "missing_from_exposure": missing, "extra_exposed": extra,
        "resources": res_names, "by_status": by_status, "by_layer": by_layer,
        "launch_s": launch_s, "fails": fails,
        "date_default": DATE_DEFAULT, "date_alt": DATE_ALT,
        "allow_write": args.allow_write, "tools_filter": args.tools or None,
    }
    (out_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    rec.log(layer="SUMMARY", tool="<done>", status="PASS",
            snippet=json.dumps(summary, ensure_ascii=False))
    rec.progress("[done] " + json.dumps(by_status, ensure_ascii=False))
    client.close()
    rec.close()


if __name__ == "__main__":
    main()
