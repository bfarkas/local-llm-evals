# chart.py runs/report.json docs/: draws the results charts for the README (one SVG per metric group)
import json, sys
from pathlib import Path

r = json.load(open(sys.argv[1]))
OUT = Path(sys.argv[2])
ROWS = [("mac-qwen36", "qwen36", "Mac"), ("mac-qwen4", "qwen4", "Mac"), ("mac-inkling", "inkling", "Mac"),
        ("pc-qwen36", "Qwen3.6 (Strata)", "PC"), ("pc-ornith", "Ornith-1.5-9B", "PC"), ("pc-sera", "SERA-8B", "PC")]
C = {"Mac": "#257de0", "PC": "#f47230"}
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"


def g(s, suite, k):
    return (r[s].get(suite) or {}).get(k)


def suites_sum(s, k):
    return sum(g(s, x, k) or 0 for x in ("evalplus", "aider", "opencode"))


def num(v, unit=""):
    return f"{v:,.0f}{unit}" if v >= 100 else f"{v:.1f}{unit}" if v < 10 and v != int(v) else f"{v:.0f}{unit}"


# panel: (title, subtitle, value(setup) -> number or None, text for None, format, better: "hi" | "lo" | None)
def pct(suite, k):
    return lambda s: g(s, suite, k)


CHARTS = [
    ("results-success.svg", "Task success", "Share of tasks whose tests pass. Higher is better.", [
        ("HumanEval+", "164 problems, base + extra tests", pct("evalplus", "rate"), "", lambda v: f"{v:.1f}%", "hi"),
        ("HumanEval (base tests)", "same 164 solutions", pct("evalplus", "base_rate"), "", lambda v: f"{v:.1f}%", "hi"),
        ("Aider Polyglot, 2 tries", "n = tasks reached in 2 h 10 min", pct("aider", "rate"), "not reached",
         None, "hi"),
        ("Aider Polyglot, 1st try", "same tasks", pct("aider", "pass_1_rate"), "not reached", lambda v: f"{v:.1f}%", "hi"),
        ("Aider well-formed", "exercises with no malformed reply", pct("aider", "well_formed_pct"), "not reached",
         lambda v: f"{v:.0f}%", "hi"),
        ("OpenCode solved", "of 6 agent tasks", pct("opencode", "success"), "", lambda v: f"{v:.0f}/6", "hi"),
    ]),
    ("results-speed.svg", "Speed", "Medians, except timeouts. Aider doesn't stream, so it has no time to first token.", [
        ("Wall time · HumanEval+", "seconds per problem, lower is better", pct("evalplus", "wall_s_median"), "", lambda v: num(v, " s"), "lo"),
        ("Wall time · Aider", "seconds per exercise, lower is better", pct("aider", "wall_s_median"), "not reached", lambda v: num(v, " s"), "lo"),
        ("Wall time · OpenCode", "seconds per agent task, lower is better", pct("opencode", "wall_s_median"), "", lambda v: num(v, " s"), "lo"),
        ("Time to first token · HumanEval+", "short prompts, lower is better", pct("evalplus", "ttft_s_median"), "", lambda v: f"{v:.1f} s", "lo"),
        ("Time to first token · OpenCode", "agent prompts, lower is better", pct("opencode", "ttft_s_median"), "", lambda v: f"{v:.1f} s", "lo"),
        ("OpenCode timeouts", "tasks that hit 12 min, of 6, lower is better", pct("opencode", "timeouts"), "", lambda v: f"{v:.0f}", "lo"),
        ("Prompt processing", "tok/s, Aider, higher is better", pct("aider", "prompt_tok_s_median"), "not reached",
         lambda v: num(v), "hi"),
        ("Generation · OpenCode", "tok/s, higher is better", pct("opencode", "gen_tok_s_median"), "", lambda v: f"{v:.0f}", "hi"),
        ("Generation · HumanEval+", "tok/s, higher is better", pct("evalplus", "gen_tok_s_median"), "", lambda v: f"{v:.0f}", "hi"),
    ]),
    ("results-agent.svg", "Tokens, tool calls and side effects", "Slow setups reached fewer Aider tasks, so their totals are lower. SERA solved no agent task.", [
        ("Tokens generated", "all three suites, thousands", lambda s: suites_sum(s, "tokens_generated") / 1000, "",
         lambda v: f"{v:,.0f}k", None),
        ("Tokens per task · HumanEval+", "per problem", pct("evalplus", "tokens_per_task"), "", lambda v: f"{v:,.0f}", None),
        ("Tokens per task · Aider", "per exercise", pct("aider", "tokens_per_task"), "not reached", lambda v: f"{v:,.0f}", None),
        ("Tokens per task · OpenCode", "per agent task", pct("opencode", "tokens_per_task"), "", lambda v: f"{v:,.0f}", None),
        ("Tool calls, total", "OpenCode, 6 tasks", pct("opencode", "tool_calls"), "", lambda v: f"{v:.0f}", None),
        ("Tool calls per task", "OpenCode", pct("opencode", "tool_calls_per_task"), "", lambda v: f"{v:.1f}", None),
        ("Invalid tool calls", "of the total, lower is better", pct("opencode", "invalid_tool_calls"), "",
         lambda v: f"{v:.0f}", "lo"),
        ("Tool calls that failed", "ran but returned an error, lower is better", pct("opencode", "oc_tool_errors"), "", lambda v: f"{v:.0f}", "lo"),
        ("Unintended code changes", "OpenCode tasks, lower is better", pct("opencode", "tasks_with_unintended_changes"),
         "", lambda v: f"{v:.0f}", "lo"),
    ]),
    ("results-resources.svg", "Memory and energy", "Peaks over the whole run. PC energy is GPU only (no CPU reading on Windows); Mac energy is the whole machine.", [
        ("Peak RAM", "model server process, GB", lambda s: r[s].get("peak_ram_mb") / 1024, "", lambda v: f"{v:.1f} GB", None),
        ("Peak VRAM", "GPU memory, GB", lambda s: (r[s].get("peak_vram_mb") or 0) / 1024 or None, "unified memory",
         lambda v: f"{v:.1f} GB", None),
        ("Peak system RAM", "whole PC, 16 GB installed", lambda s: (r[s].get("peak_system_ram_mb") or 0) / 1024 or None, "not measured",
         lambda v: f"{v:.1f} GB", None),
        ("Swap growth", "during the run", lambda s: r[s].get("swap_growth_mb"), "not measured", lambda v: f"{v:,.0f} MB", None),
        ("Energy per solved task · HumanEval+", "Wh, lower is better", pct("evalplus", "wh_per_success"), "", lambda v: f"{v:.2f} Wh", "lo"),
        ("Energy per solved task · Aider", "Wh, lower is better", pct("aider", "wh_per_success"), "no solved task", lambda v: f"{v:.1f} Wh", "lo"),
        ("Energy per solved task · OpenCode", "Wh, lower is better", pct("opencode", "wh_per_success"), "no solved task", lambda v: f"{v:.1f} Wh", "lo"),
        ("Energy, whole run", "all suites, Wh", lambda s: suites_sum(s, "energy_wh"), "", lambda v: f"{v:.0f} Wh", None),
    ]),
]


def aider_fmt(s, v):
    return f"{v:.0f}% (n={g(s, 'aider', 'n')})"


def chart(name, title, sub, panels):
    W, LX, PX, PW, GAP, RH, PER = 1000, 24, 190, 250, 20, 34, 3
    bands = [panels[i:i + PER] for i in range(0, len(panels), PER)]
    BH = 58 + RH * 6 + 22
    H = 84 + BH * len(bands) + 10
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">',
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         f'<text x="24" y="34" font-size="20" font-weight="700" fill="#191919">{title}</text>',
         f'<text x="24" y="56" font-size="13" fill="#555">{sub}</text>',
         f'<rect x="{W - 170}" y="22" width="12" height="12" rx="2" fill="{C["Mac"]}"/><text x="{W - 152}" y="33" font-size="13" fill="#191919">MacBook Air M4</text>',
         f'<rect x="{W - 170}" y="42" width="12" height="12" rx="2" fill="{C["PC"]}"/><text x="{W - 152}" y="53" font-size="13" fill="#191919">RTX 4060 Ti PC</text>']
    for b, band in enumerate(bands):
        top = 84 + b * BH + 52
        for i, (sid, label, m) in enumerate(ROWS):
            y = top + i * RH
            if i == 3:
                o.append(f'<line x1="{LX}" x2="{W - 24}" y1="{y - 2}" y2="{y - 2}" stroke="#e2e2e2"/>')
            o.append(f'<text x="{LX}" y="{y + RH / 2 + 5}" font-size="14" fill="#191919">{label}</text>')
            o.append(f'<text x="{LX + 128}" y="{y + RH / 2 + 5}" font-size="12" fill="#888">{m}</text>')
        for j, (pt, ps, f, none, fmt, better) in enumerate(band):
            x0 = PX + j * (PW + GAP)
            o.append(f'<text x="{x0}" y="{top - 26}" font-size="14" font-weight="600" fill="#191919">{pt}</text>')
            o.append(f'<text x="{x0}" y="{top - 10}" font-size="11.5" fill="#666">{ps}</text>')
            o.append(f'<line x1="{x0}" x2="{x0}" y1="{top}" y2="{top + RH * 6}" stroke="#bbb"/>')
            vals = [f(s) for s, _, _ in ROWS]
            ok = [v for v in vals if v is not None]
            mx = max(ok) or 1
            best = (max(ok) if better == "hi" else min(ok)) if better and ok and len(set(ok)) > 1 else None
            for i, ((sid, label, m), v) in enumerate(zip(ROWS, vals)):
                y = top + i * RH + 7
                if v is None:
                    o.append(f'<text x="{x0 + 6}" y="{y + 15}" font-size="12" fill="#888">{none}</text>')
                    continue
                txt = fmt(v) if fmt else aider_fmt(sid, v)
                w = (PW - 92) * v / mx
                if w >= 6:
                    o.append(f'<path d="M{x0} {y}h{w - 4:.1f}a4 4 0 0 1 4 4v12a4 4 0 0 1-4 4h-{w - 4:.1f}z" fill="{C[m]}"><title>{label}: {txt}</title></path>')
                elif v > 0:  # too short for rounded ends: a plain stub keeps the value visible
                    w = 3
                    o.append(f'<rect x="{x0}" y="{y}" width="3" height="20" fill="{C[m]}"/>')
                else:
                    w = 0
                bw = ' font-weight="700"' if v == best else ''
                o.append(f'<text x="{x0 + w + 6:.1f}" y="{y + 15}" font-size="12.5" fill="#191919"{bw}>{txt}</text>')
    if any(p[5] for p in panels):
        o.append(f'<text x="24" y="{H - 14}" font-size="11.5" fill="#777">Bold = best in a column where better is clear. Samples: 164 HumanEval+, ≤ 12 Aider, 6 OpenCode tasks per setup.</text>')
    o.append('</svg>')
    (OUT / name).write_text("\n".join(o))


for c in CHARTS:
    chart(*c)
