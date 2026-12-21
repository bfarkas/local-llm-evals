#!/usr/bin/env python3
"""Measuring proxy for OpenAI-compatible servers.

proxy.py PORT UPSTREAM LOG [--key-file F] [--max-tokens N] [--tag-file F]
Forwards every request to UPSTREAM (adds the API key if given), streams responses through unchanged,
caps max_tokens, asks for usage in streams, and appends one JSON line per chat request to LOG:
time to first token, generation time, tokens, tool calls and invalid tool calls, server timings.
The tag file holds the current task name (written by the harness); it is copied into each log line.
"""
import http.client, json, sys, threading, time, urllib.parse, argparse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

ap = argparse.ArgumentParser()
ap.add_argument("port", type=int); ap.add_argument("upstream"); ap.add_argument("log")
ap.add_argument("--key-file"); ap.add_argument("--max-tokens", type=int, default=8192)
ap.add_argument("--tag-file")
A = ap.parse_args()
UP = urllib.parse.urlparse(A.upstream)
KEY = open(A.key_file).read().strip() if A.key_file else None
LOCK = threading.Lock()


def tag():
    try:
        return open(A.tag_file).read().strip() if A.tag_file else ""
    except OSError:
        return ""


def check_tool_calls(calls, tools):
    """Return (count, invalid, reasons). Invalid: unknown tool, arguments not a JSON object, required key missing."""
    spec = {t["function"]["name"]: t["function"].get("parameters") or {} for t in tools or [] if t.get("function")}
    bad, why = 0, []
    for c in calls:
        name, args = c.get("name") or "", c.get("arguments") or ""
        reason = None
        if name not in spec:
            reason = f"unknown tool {name!r}"
        else:
            try:
                obj = json.loads(args) if args.strip() else {}
                if not isinstance(obj, dict):
                    reason = "arguments not an object"
                else:
                    missing = [k for k in spec[name].get("required", []) if k not in obj]
                    if missing:
                        reason = f"{name}: missing {missing}"
            except json.JSONDecodeError:
                reason = f"{name}: arguments not JSON"
        if reason:
            bad += 1; why.append(reason)
    return len(calls), bad, why


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _forward(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n else b""
        req = None
        if self.command == "POST" and self.path.rstrip("/").endswith("chat/completions"):
            try:
                req = json.loads(body)
                cap = A.max_tokens
                for k in ("max_tokens", "max_completion_tokens"):
                    if k in req and req[k]:
                        req[k] = min(int(req[k]), cap)
                if not req.get("max_tokens") and not req.get("max_completion_tokens"):
                    req["max_tokens"] = cap
                if req.get("stream"):
                    req.setdefault("stream_options", {})["include_usage"] = True
                body = json.dumps(req).encode()
            except Exception:
                req = None
        hdrs = {k: v for k, v in self.headers.items() if k.lower() not in ("host", "content-length", "authorization", "connection", "accept-encoding")}
        if KEY:
            hdrs["Authorization"] = f"Bearer {KEY}"
        hdrs["Content-Length"] = str(len(body))
        conn_cls = http.client.HTTPSConnection if UP.scheme == "https" else http.client.HTTPConnection
        conn = conn_cls(UP.hostname, UP.port, timeout=3600)
        t0 = time.time()
        rec = {"tag": tag(), "t_start": round(t0, 3), "path": self.path, "model": (req or {}).get("model")}
        try:
            conn.request(self.command, (UP.path.rstrip("/") + self.path) if UP.path not in ("", "/") else self.path, body, hdrs)
            r = conn.getresponse()
        except Exception as e:
            self.send_error(502, str(e)); rec["error"] = str(e); self._log(req, rec); return
        self.send_response(r.status)
        for k, v in r.getheaders():
            if k.lower() not in ("transfer-encoding", "content-length", "connection"):
                self.send_header(k, v)
        self.send_header("Transfer-Encoding", "chunked"); self.end_headers()
        rec["status"] = r.status
        stream = bool(req and req.get("stream"))
        buf, raw, first, calls, usage, timings, chunks = b"", [], None, {}, None, None, 0
        text_chars = reason_chars = 0
        while True:
            data = r.read1(65536) if hasattr(r, "read1") else r.read(65536)
            if not data:
                break
            self.wfile.write(b"%x\r\n%s\r\n" % (len(data), data)); self.wfile.flush()
            if req is None:
                continue
            if not stream:
                raw.append(data); continue
            buf += data
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                line = line.strip()
                if not line.startswith(b"data:") or line[5:].strip() == b"[DONE]":
                    continue
                try:
                    ev = json.loads(line[5:])
                except Exception:
                    continue
                usage = ev.get("usage") or usage
                timings = ev.get("timings") or timings
                for ch in ev.get("choices") or []:
                    d = ch.get("delta") or {}
                    got = False
                    if d.get("content"):
                        text_chars += len(d["content"]); got = True
                    rc = d.get("reasoning_content") or d.get("reasoning")
                    if rc:
                        reason_chars += len(rc); got = True
                    for tc in d.get("tool_calls") or []:
                        got = True
                        c = calls.setdefault(tc.get("index", 0), {"name": "", "arguments": ""})
                        f = tc.get("function") or {}
                        c["name"] += f.get("name") or ""
                        c["arguments"] += f.get("arguments") or ""
                    if got:
                        chunks += 1
                        if first is None:
                            first = time.time()
        self.wfile.write(b"0\r\n\r\n"); self.wfile.flush()
        t1 = time.time()
        if req is None:
            return
        if not stream:
            try:
                j = json.loads(b"".join(raw)); usage = j.get("usage"); timings = j.get("timings")
                m = (j.get("choices") or [{}])[0].get("message") or {}
                text_chars = len(m.get("content") or ""); reason_chars = len(m.get("reasoning_content") or "")
                calls = {i: {"name": t["function"]["name"], "arguments": t["function"].get("arguments") or ""} for i, t in enumerate(m.get("tool_calls") or [])}
            except Exception:
                pass
        rec.update(t_first=round(first, 3) if first else None, t_end=round(t1, 3), stream=stream,
                   ttft=round(first - t0, 3) if first else None, total_s=round(t1 - t0, 3),
                   chunks=chunks, text_chars=text_chars, reasoning_chars=reason_chars)
        if usage:
            rec["prompt_tokens"] = usage.get("prompt_tokens")
            rec["completion_tokens"] = usage.get("completion_tokens")
            det = usage.get("prompt_tokens_details") or {}
            rec["cached_tokens"] = det.get("cached_tokens")
            rd = usage.get("completion_tokens_details") or {}
            rec["reasoning_tokens"] = rd.get("reasoning_tokens")
        if timings:
            rec["server_timings"] = {k: timings.get(k) for k in ("prompt_n", "prompt_ms", "prompt_per_second", "predicted_n", "predicted_ms", "predicted_per_second", "cache_n")}
        n, bad, why = check_tool_calls(list(calls.values()), req.get("tools"))
        rec.update(tool_calls=n, invalid_tool_calls=bad, invalid_reasons=why, n_tools_offered=len(req.get("tools") or []),
                   n_messages=len(req.get("messages") or []))
        self._log(req, rec)

    def _log(self, req, rec):
        with LOCK, open(A.log, "a") as f:
            f.write(json.dumps(rec) + "\n")

    do_GET = do_POST = _forward


ThreadingHTTPServer.daemon_threads = True
ThreadingHTTPServer(("127.0.0.1", A.port), H).serve_forever()
