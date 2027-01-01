#!/usr/bin/env python3
"""T6 re-verification pass against the INSTALLED clone server.

Distinguishes transient failures (TAIFEX cooldown, startup-sync race, cold
first-call latency) from persistent defects. Reuses a minimal JSON-RPC stdio
client (same protocol as tests/field/run_field_smoke.py).
"""
import json, re, selectors, subprocess, sys, time
from pathlib import Path

SERVER = "/home/sensei/.pi/agent/git/github.com/Nowng/bawan/bin/bawan-mcp"
CWD = "/home/sensei/.pi/agent/git/github.com/Nowng/bawan"
ERRLOG = Path("/tmp/field_test_20270101/reverify.stderr.log")


class Client:
    def __init__(self):
        self._id = 0
        self.proc = subprocess.Popen(
            [SERVER], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=ERRLOG.open("w"), cwd=CWD, text=True, bufsize=1)

    def _read_line(self, timeout):
        sel = selectors.DefaultSelector()
        sel.register(self.proc.stdout, selectors.EVENT_READ)
        try:
            if not sel.select(timeout):
                raise TimeoutError(f"no response within {timeout}s")
            return self.proc.stdout.readline()
        finally:
            sel.close()

    def request(self, method, params, timeout=120.0):
        self._id += 1
        rid = self._id
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": rid,
                                          "method": method, "params": params or {}}) + "\n")
        self.proc.stdin.flush()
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
                    raise RuntimeError(json.dumps(msg["error"], ensure_ascii=False))
                return msg["result"]

    def notify(self, method, params=None):
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": method,
                                          "params": params or {}}) + "\n")
        self.proc.stdin.flush()

    def call(self, name, args=None):
        r = self.request("tools/call", {"name": name, "arguments": args or {}}, timeout=100.0)
        texts = [c.get("text", "") for c in r.get("content", []) if c.get("type") == "text"]
        return {"isError": bool(r.get("isError")), "text": " ".join(texts)}


def main():
    c = Client()
    t0 = time.time()
    res = c.request("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                                   "clientInfo": {"name": "bawan-reverify", "version": "0.1"}}, timeout=300.0)
    c.notify("notifications/initialized")
    print(f"[init] {time.time()-t0:.1f}s serverInfo={res.get('serverInfo')}")

    def probe(label, tool, args=None, extract=None):
        t = time.time()
        try:
            r = c.call(tool, args)
            txt = r["text"]
            out = extract(txt) if extract else txt[:260].replace("\n", " ")
            print(f"[{time.time()-t:.1f}s] {label} {tool} isError={r['isError']} → {out}")
        except Exception as e:
            print(f"[{time.time()-t:.1f}s] {label} {tool} EXC {type(e).__name__}: {str(e)[:200]}")

    # 1) index history: full December rows around month end
    probe("T4-index", "get_taiex_index_history", {},
          extract=lambda s: " || ".join(m.group(0) for m in re.finditer(r"115/12/(?:29|30|31) \|[^|]*\|[^|]*\|[^|]*", s)) or s[:200].replace("\n", " "))
    # 2) exchange rates freshness
    probe("T4-fx", "get_exchange_rates", {},
          extract=lambda s: (re.findall(r"2026-12-\d\d \|[^|]*", s)[:3] or ["no-Dec-rows"]) and str(re.findall(r"2026-1[12]-\d\d", s)[-3:]) + " | tail: " + s[-160:].replace("\n", " "))
    # 3) macro tools after startup sync
    probe("T6-macro_latest", "macro_latest", {}, extract=lambda s: s[:220].replace("\n", " "))
    probe("T6-briefing", "post_market_briefing", {},
          extract=lambda s: json.loads(s).get("sections", {}) if s.startswith("{") else s[:200])
    # 4) persistent env gaps
    probe("T6-md_stocks", "market_data_list_symbols", {}, extract=lambda s: s[:180].replace("\n", " "))
    # 5) TAIFEX cooldown lifted?
    probe("T6-taifex", "get_daily_futures_market_report", {}, extract=lambda s: s[:180].replace("\n", " "))
    # 6) signal re-check
    probe("T6-cycle", "get_business_cycle_indicators", {}, extract=lambda s: s[:200].replace("\n", " "))
    c.proc.terminate()


if __name__ == "__main__":
    main()
