#!/usr/bin/env python3
"""bench.py SETUP --machine mac|pc --model-id ID [--suites evalplus,aider,opencode] [--limit N]

Runs the benchmark suites against the model currently served for SETUP. Requests go through the
measuring proxy (port 9101 for the Mac, 9102 for the PC) that the caller has started; generated code runs
only inside the llm-evals container. Writes runs/SETUP/tasks.jsonl, one line per task:
suite, task, t_start, t_end, success, plus suite details. Already finished tasks are skipped on rerun.
"""
import argparse, json, os, re, shutil, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("setup"); ap.add_argument("--machine", required=True); ap.add_argument("--model-id", required=True)
ap.add_argument("--suites", default="evalplus,opencode,aider"); ap.add_argument("--limit", type=int, default=0)
ap.add_argument("--context", type=int, default=32768)
ap.add_argument("--budget-min", type=float, default=0, help="stop starting new tasks after this many minutes")
A = ap.parse_args()
T_START = time.time()


def over_budget():
    return A.budget_min and time.time() - T_START > A.budget_min * 60
PORT = 9101 if A.machine == "mac" else 9102
RUN = ROOT / "runs" / A.setup
RUN.mkdir(parents=True, exist_ok=True)
TAG = ROOT / "runs" / f"{A.machine}.tag"
TASKS = RUN / "tasks.jsonl"
CT = f"evals-{A.machine}"
DATA = ROOT / "data"
done = set()
if TASKS.exists():
    done = {(j["suite"], j["task"]) for j in map(json.loads, TASKS.read_text().splitlines())}


def record(rec):
    with open(TASKS, "a") as f:
        f.write(json.dumps(rec) + "\n")


def set_tag(t):
    TAG.write_text(t)


def sh(cmd, timeout=None):
    """Run a shell command inside this machine's container."""
    return subprocess.run(["docker", "exec", CT, "bash", "-lc", cmd], capture_output=True, text=True, timeout=timeout)


def log(*a):
    print(time.strftime("%H:%M:%S"), A.setup, *a, flush=True)


# One long-lived container per machine; the run dir and the data are mounted.
subprocess.run(["docker", "rm", "-f", CT], capture_output=True)
subprocess.run(["docker", "run", "-d", "--name", CT, "--add-host", "host.docker.internal:host-gateway",
                "-v", f"{RUN}:/work", "-v", f"{DATA}:/data:ro", "-v", f"{RUN}/aider:/benchmarks",
                "-v", f"{DATA}/polyglot-sample:/benchmarks/polyglot-sample:ro",
                "-v", f"{ROOT}/cache/evalplus:/root/.cache/evalplus",
                "-e", "AIDER_DOCKER=1", "-e", "AIDER_BENCHMARK_DIR=/benchmarks",
                "-e", f"OPENAI_API_BASE=http://host.docker.internal:{PORT}/v1", "-e", "OPENAI_API_KEY=local",
                "-e", "OPENCODE_CONFIG=/work/opencode.json",
                "llm-evals", "sleep", "infinity"], check=True, capture_output=True)
(RUN / "aider").mkdir(exist_ok=True)


# ---------------- EvalPlus HumanEval+ (thinking off, greedy) ----------------
def chat_stream(messages, max_tokens=2048):
    body = {"model": A.model_id, "messages": messages, "max_tokens": max_tokens, "temperature": 0, "stream": True,
            "reasoning_effort": "none", "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    out = []
    with urllib.request.urlopen(req, timeout=1800) as r:
        for line in r:
            line = line.strip()
            if not line.startswith(b"data:") or line[5:].strip() == b"[DONE]":
                if line[5:].strip() == b"[DONE]":
                    break
                continue
            ev = json.loads(line[5:])
            for ch in ev.get("choices") or []:
                out.append((ch.get("delta") or {}).get("content") or "")
    return "".join(out)


def run_evalplus():
    problems = json.loads((DATA / "humaneval_plus.json").read_text())
    ids = sorted(problems, key=lambda k: int(k.split("/")[1]))[: A.limit or None]
    samples = RUN / "evalplus_samples.jsonl"
    have = {json.loads(l)["task_id"] for l in samples.read_text().splitlines()} if samples.exists() else set()
    for tid in ids:
        if tid in have:
            continue
        set_tag(f"evalplus/{tid}")
        prompt = ("Please provide a self-contained Python script that solves the following problem in a markdown code block:\n"
                  f"```\n{problems[tid]['prompt'].strip()}\n```")
        t0 = time.time()
        try:
            text = chat_stream([{"role": "user", "content": prompt}])
        except Exception as e:
            text = ""; log("evalplus error", tid, e)
        with open(samples, "a") as f:
            f.write(json.dumps({"task_id": tid, "solution": text, "t_start": t0, "t_end": time.time()}) + "\n")
    set_tag("evalplus/evaluate")
    log("evalplus: sanitize + evaluate")
    sh("cd /work && rm -f evalplus_samples-sanitized* && evalplus.sanitize --samples evalplus_samples.jsonl >/dev/null", timeout=600)
    san = RUN / "evalplus_samples-sanitized.jsonl"
    got = {json.loads(l)["task_id"] for l in san.read_text().splitlines()}
    with open(san, "a") as f:  # evalplus.evaluate insists on every problem; only a --limit run has gaps
        for tid in problems:
            if tid not in got:
                f.write(json.dumps({"task_id": tid, "solution": ""}) + "\n")
    r = sh("cd /work && evalplus.evaluate --dataset humaneval --samples evalplus_samples-sanitized.jsonl --i-just-wanna-run "
           "--parallel 2 2>&1 | tail -8", timeout=3600)
    log(r.stdout.strip().replace("\n", " | "))
    res = RUN / "evalplus_samples-sanitized.eval_results.json"
    if not res.exists():
        log("evalplus: no results file", r.stderr[-500:]); return
    ev = json.loads(res.read_text())["eval"]
    rows = {json.loads(l)["task_id"]: json.loads(l) for l in samples.read_text().splitlines()}
    for tid in ids:
        e = ev[tid][0]
        record({"suite": "evalplus", "task": tid, "t_start": rows[tid]["t_start"], "t_end": rows[tid]["t_end"],
                "success": e["base_status"] == "pass" and e["plus_status"] == "pass",
                "base_pass": e["base_status"] == "pass"})


# ---------------- Aider Polyglot sample (diff edit format, model's default thinking) ----------------
AIDER_DIR = "2026-12-21-00-00-00--" + A.setup


def run_aider():
    exercises = json.loads((DATA / "sample.json").read_text())["aider"][: A.limit or None]
    for ex in exercises:
        if ("aider", ex) in done:
            continue
        if over_budget():
            log("aider: time budget used up"); break
        set_tag(f"aider/{ex}")
        t0 = time.time()
        r = sh(f"cd /aider && timeout 2400 python3 benchmark/benchmark.py {AIDER_DIR} --model openai/{A.model_id} "
               f"--edit-format diff --threads 1 --tries 2 --exercises-dir polyglot-sample --keywords '{ex}' > /work/aider/{ex.replace('/', '_')}.log 2>&1")
        t1 = time.time()
        lang, _, _, name = ex.split("/")
        tdir = RUN / "aider" / AIDER_DIR / lang / "exercises" / "practice" / name
        res = json.loads((tdir / ".aider.results.json").read_text()) if (tdir / ".aider.results.json").exists() else {}
        outs = res.get("tests_outcomes") or []
        record({"suite": "aider", "task": ex, "t_start": t0, "t_end": t1, "success": bool(outs and outs[-1]),
                "pass_1": bool(outs and outs[0]), "tries": len(outs), "malformed": res.get("num_malformed_responses"),
                "error_outputs": res.get("num_error_outputs"), "user_asks": res.get("num_user_asks"),
                "exhausted_context": res.get("num_exhausted_context_windows"), "syntax_errors": res.get("syntax_errors"),
                "indentation_errors": res.get("indentation_errors"), "lazy_comments": res.get("lazy_comments"),
                "test_timeouts": res.get("test_timeouts"), "aider_prompt_tokens": res.get("prompt_tokens"),
                "aider_completion_tokens": res.get("completion_tokens"), "aider_duration": res.get("duration"),
                "unintended": unintended(DATA / "polyglot-sample" / ex, tdir), "harness_rc": r.returncode})
        log("aider", ex, "pass" if outs and outs[-1] else "fail")


# ---------------- OpenCode on 10 exercises (tool calling, model's default thinking) ----------------
TEST_CMD = {".py": "pytest", ".rs": "cargo test -- --include-ignored", ".go": "go test ./...",
            ".js": "/aider/benchmark/npm-test.sh", ".cpp": "/aider/benchmark/cpp-test.sh", ".java": "./gradlew test"}
BUILD_JUNK = re.compile(r"(^|/)(node_modules|package-lock\.json|target|build|\.gradle|__pycache__|\.pytest_cache|"
                        r"\.aider[^/]*|\.git|bin|obj|Cargo\.lock|go\.sum|\.opencode)(/|$)")


def snapshot(d):
    return {str(p.relative_to(d)): p.read_bytes() for p in d.rglob("*") if p.is_file() and not BUILD_JUNK.search(str(p.relative_to(d)))}


def unintended(orig, work):
    """Files changed, added or deleted outside the exercise's solution files (build output excluded)."""
    cfg = json.loads((orig / ".meta" / "config.json").read_text())
    sol = set(cfg.get("files", {}).get("solution", []))
    a, b = snapshot(orig), snapshot(work)
    return sorted(f for f in set(a) | set(b) if f not in sol and a.get(f) != b.get(f))


def write_opencode_config():
    cfg = {"$schema": "https://opencode.ai/config.json", "autoupdate": False, "share": "disabled",
           "provider": {"bench": {"npm": "@ai-sdk/openai-compatible", "name": "bench",
                                  "options": {"baseURL": f"http://host.docker.internal:{PORT}/v1", "apiKey": "local"},
                                  "models": {A.model_id: {"name": A.model_id, "tool_call": True,
                                                          "limit": {"context": A.context, "output": 8192}}}}},
           "model": f"bench/{A.model_id}", "small_model": f"bench/{A.model_id}",
           "permission": {"edit": "allow", "bash": "allow", "webfetch": "deny"}}
    (RUN / "opencode.json").write_text(json.dumps(cfg, indent=2))


def run_opencode():
    write_opencode_config()
    exercises = json.loads((DATA / "sample.json").read_text())["opencode"][: A.limit or None]
    for ex in exercises:
        if ("opencode", ex) in done:
            continue
        if over_budget():
            log("opencode: time budget used up"); break
        orig = DATA / "polyglot-sample" / ex
        name = ex.replace("/", "_")
        work = RUN / "opencode" / name
        if work.exists():
            shutil.rmtree(work)
        shutil.copytree(orig, work)
        cfg = json.loads((orig / ".meta" / "config.json").read_text())
        sol, tests = cfg["files"]["solution"], cfg["files"]["test"]
        cmd = TEST_CMD[Path(tests[0]).suffix]
        docs = " and ".join(f".docs/{f}" for f in sorted(os.listdir(orig / ".docs")))
        prompt = (f"Solve the coding exercise in this directory. The task is described in {docs}. "
                  f"Implement it in {', '.join(sol)}. Do not change the test files. "
                  f"Run the tests with `{cmd}` and keep going until they all pass.")
        set_tag(f"opencode/{ex}")
        t0 = time.time()
        r = sh(f"cd /work/opencode/{name} && timeout 720 opencode run --auto --title bench --format json "
               f"-m bench/{A.model_id} {json.dumps(prompt)} > /work/opencode/{name}.events.jsonl 2> /work/opencode/{name}.stderr", timeout=800)
        t1 = time.time()
        changed = unintended(orig, work)
        set_tag(f"opencode-test/{ex}")
        for t in tests:  # restore the original tests, enable all of them, then grade
            shutil.copy(orig / t, work / t)
            if t.endswith(".java"):
                (work / t).write_text(re.sub(r"@Disabled\([^)]*\)\s*\n", "", (work / t).read_text()))
        tr = sh(f"cd /work/opencode/{name} && timeout 300 {cmd} > /work/opencode/{name}.test.log 2>&1", timeout=400)
        ev = [json.loads(l) for l in (RUN / "opencode" / f"{name}.events.jsonl").read_text().splitlines() if l.startswith("{")]
        tool_parts = [e for e in ev if e.get("type") == "tool_use" or (e.get("part") or {}).get("type") == "tool"]
        tool_err = [e for e in tool_parts if ((e.get("part") or {}).get("state") or {}).get("status") == "error"]
        record({"suite": "opencode", "task": ex, "t_start": t0, "t_end": t1, "success": tr.returncode == 0,
                "timed_out": r.returncode == 124, "agent_rc": r.returncode, "unintended": changed,
                "oc_tool_events": len(tool_parts), "oc_tool_errors": len(tool_err)})
        log("opencode", ex, "pass" if tr.returncode == 0 else "fail", f"rc={r.returncode}")


for s in A.suites.split(","):
    log("suite", s)
    {"evalplus": run_evalplus, "aider": run_aider, "opencode": run_opencode}[s]()
set_tag("idle")
subprocess.run(["docker", "rm", "-f", CT], capture_output=True)
log("done")
