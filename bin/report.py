#!/usr/bin/env python3
"""report.py [SETUP ...]: summarize runs/SETUP/{tasks,proxy,monitor}.jsonl into runs/REPORT.md and runs/report.json."""
import json, statistics as st, sys
from pathlib import Path

RUNS = Path(__file__).resolve().parent.parent / "runs"
setups = sys.argv[1:] or sorted(p.name for p in RUNS.iterdir() if (p / "tasks.jsonl").exists() and not p.name.startswith("smoke"))


def jl(p):
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def ppsec(p):
    # Splash and llama.cpp report prompt_n including cached tokens; only uncached ones cost time
    st = p.get("server_timings") or {}
    n = (st.get("prompt_n") or 0) - (st.get("cache_n") or 0)
    if st.get("prompt_ms") and n >= 512: return n / st["prompt_ms"] * 1000
    if not st and p.get("ttft") and (p.get("prompt_tokens") or 0) - (p.get("cached_tokens") or 0) >= 512:
        return (p["prompt_tokens"] - (p.get("cached_tokens") or 0)) / p["ttft"]


def real_changes(suite, t):
    # Harness artifacts, not model edits: Aider's harness un-skips tests itself (xtest, @Disabled);
    # npm-test.sh rewrites *.spec.js when anyone runs it; CMakeLists breaks because the task folder is
    # named cpp_exercises_practice_X; core is a crash dump.
    if suite == "aider": return []
    return [f for f in t.get("unintended") or [] if not (f.endswith(".spec.js") or f in ("CMakeLists.txt", "core", "CMakeCache.txt") or f.startswith("CMakeFiles/"))]


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(st.median(xs), 1) if xs else None


def energy_wh(samples, key, t0, t1):
    """Integrate power over [t0, t1] from samples (step function: each sample holds until the next)."""
    e, prev = 0.0, None
    for s in samples:
        if s.get(key) is None:
            continue
        if prev and s["t"] > t0 and prev["t"] < t1:
            a, b = max(prev["t"], t0), min(s["t"], t1)
            if b > a:
                e += prev[key] * (b - a)
        prev = s
    return e / 3600


rows = {}
for name in setups:
    d = RUNS / name
    tasks, prox, mon = jl(d / "tasks.jsonl"), jl(d / "proxy.jsonl"), jl(d / "monitor.jsonl")
    pc = name.startswith("pc-")
    pkey = "gpu_w" if pc else "power_w"
    r = {"setup": name}
    for suite in ("evalplus", "aider", "opencode"):
        ts = [t for t in tasks if t["suite"] == suite]
        if not ts:
            continue
        reqs = [p for p in prox if (p.get("tag") or "").startswith(suite + "/") and p.get("status") == 200]
        ok = sum(t["success"] for t in ts)
        s = {"n": len(ts), "success": ok, "rate": round(100 * ok / len(ts), 1),
             "wall_s_median": med([t["t_end"] - t["t_start"] for t in ts]),
             "requests": len(reqs),
             "ttft_s_median": med([p.get("ttft") for p in reqs if p.get("stream")]),
             "gen_tok_s_median": med([(p.get("server_timings") or {}).get("predicted_per_second") or
                                      (p["completion_tokens"] / (p["t_end"] - p["t_first"]) if p.get("t_first") and p.get("completion_tokens") and p["t_end"] > p["t_first"] else None)
                                      for p in reqs if (p.get("completion_tokens") or 0) >= 64]),
             "prompt_tok_s_median": med([ppsec(p) for p in reqs]),
             "tokens_generated": sum(p.get("completion_tokens") or 0 for p in reqs),
             "tokens_per_task": round(sum(p.get("completion_tokens") or 0 for p in reqs) / len(ts)),
             "tool_calls": sum(p.get("tool_calls") or 0 for p in reqs),
             "invalid_tool_calls": sum(p.get("invalid_tool_calls") or 0 for p in reqs)}
        e = sum(energy_wh(mon, pkey, t["t_start"], t["t_end"]) for t in ts)
        s["energy_wh"] = round(e, 2)
        s["wh_per_success"] = round(e / ok, 3) if ok else None
        if suite == "evalplus":
            s["base_rate"] = round(100 * sum(t.get("base_pass", False) for t in ts) / len(ts), 1)
        if suite == "aider":
            s["pass_1_rate"] = round(100 * sum(t.get("pass_1", False) for t in ts) / len(ts), 1)
            s["malformed_responses"] = sum(t.get("malformed") or 0 for t in ts)
            s["well_formed_pct"] = round(100 * (1 - sum(1 for t in ts if t.get("malformed")) / len(ts)), 1)
        if suite == "opencode":
            s["tool_calls_per_task"] = round(s["tool_calls"] / len(ts), 1)
            s["timeouts"] = sum(t.get("timed_out", False) for t in ts)
            s["oc_tool_errors"] = sum(t.get("oc_tool_errors") or 0 for t in ts)
        if suite in ("aider", "opencode"):
            s["tasks_with_unintended_changes"] = sum(1 for t in ts if real_changes(suite, t))
            s["unintended_files"] = sorted({f"{t['task'].split('/')[-1]}:{f}" for t in ts for f in real_changes(suite, t)})
        r[suite] = s
    r["peak_ram_mb"] = max((m.get("server_mb") or 0 for m in mon), default=None)
    if pc:
        r["peak_vram_mb"] = max((m.get("vram_mb") or 0 for m in mon), default=None)
        r["peak_system_ram_mb"] = max((m.get("ram_used_mb") or 0 for m in mon), default=None)
    else:
        sw = [m["swap_mb"] for m in mon if m.get("swap_mb") is not None]
        r["swap_growth_mb"] = round(max(sw) - sw[0]) if sw else None
    rows[name] = r

(RUNS / "report.json").write_text(json.dumps(rows, indent=1))


def g(r, suite, k, unit=""):
    v = (r.get(suite) or {}).get(k)
    return "–" if v is None else f"{v}{unit}"


L = ["| Setup | HumanEval+ (HumanEval) | Aider polyglot pass 2 (pass 1) | Aider well-formed | OpenCode solved | Wall s/task: EvalPlus · Aider · OpenCode |"
     " TTFT s (OpenCode) | Prompt tok/s | Gen tok/s | Tokens/task: Aider · OpenCode | Tool calls/task (invalid) | Unintended changes: Aider · OpenCode |"
     " Peak RAM MB | Peak VRAM MB | Wh/solved task: Aider · OpenCode |",
     "|" + " --- |" * 15]
for r in rows.values():
    L.append(f"| {r['setup']} | {g(r,'evalplus','rate','%')} ({g(r,'evalplus','base_rate','%')}) | {g(r,'aider','rate','%')} ({g(r,'aider','pass_1_rate','%')}) | "
             f"{g(r,'aider','well_formed_pct','%')} | {g(r,'opencode','success')}/{g(r,'opencode','n')} | "
             f"{g(r,'evalplus','wall_s_median')} · {g(r,'aider','wall_s_median')} · {g(r,'opencode','wall_s_median')} | {g(r,'opencode','ttft_s_median')} | "
             f"{g(r,'aider','prompt_tok_s_median')} | {g(r,'evalplus','gen_tok_s_median')} | {g(r,'aider','tokens_per_task')} · {g(r,'opencode','tokens_per_task')} | "
             f"{g(r,'opencode','tool_calls_per_task')} ({g(r,'opencode','invalid_tool_calls')}) | "
             f"{g(r,'aider','tasks_with_unintended_changes')} · {g(r,'opencode','tasks_with_unintended_changes')} | "
             f"{r.get('peak_ram_mb')} | {r.get('peak_vram_mb', 'unified')} | {g(r,'aider','wh_per_success')} · {g(r,'opencode','wh_per_success')} |")
(RUNS / "REPORT.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
