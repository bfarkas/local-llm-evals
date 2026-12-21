# local-llm-evals

Coding benchmarks for local LLMs on a 24 GB MacBook Air M4 and an 8 GB RTX 4060 Ti gaming PC, run on 2026-12-21:
how well each setup solves coding tasks, how fast, and at what memory and energy cost.

Three suites, all graded by tests:

- [EvalPlus](https://github.com/evalplus/evalplus) HumanEval+ (164 problems)
- a 12-exercise sample of [Aider's Polyglot benchmark](https://aider.chat/docs/leaderboards/)
- 6 Polyglot exercises solved as real agent runs in [OpenCode](https://opencode.ai)

![How the benchmark runs: bench.py on the Mac drives three suites in Docker; two measuring proxies forward requests to Splash on the Mac and to llama.cpp or Strata on the PC; a monitor records power and memory](docs/setup.svg)

## Setups

| Setup | Hardware | Model and quant | Engine, context |
| --- | --- | --- | --- |
| mac-qwen36 | MacBook Air M4, 24 GB | Qwen3.6-35B-A3B, `unsloth/Qwen3.6-35B-A3B-GGUF` UD-Q2_K_XL (12.3 GB) | Splash 1.9.0, 64K |
| mac-qwen4 | same | Qwen4-35B-A3B, `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF` IQ3_XXS + Q8_0 n-gram table | Splash 1.9.0, 64K (`--max-memory 16G`) |
| mac-inkling | same | Inkling-2-Mini, `unsloth/Inkling-2-Mini-GGUF` UD-IQ3_XXS (11.7 GB) | Splash 1.9.0, 64K |
| pc-ornith | Ryzen 5 3600, 16 GB, RTX 4060 Ti 8 GB | Ornith-1.5-9B, `ornith-ai/Ornith-1.5-9B-GGUF` Q4_K_M | llama.cpp b13559 CUDA, 32K, q8_0 KV |
| pc-qwen36 | same | Qwen3.6-35B-A3B UD-Q2_K_XL (experts partly on CPU) | Strata 0.2.35, 32K |
| pc-sera | same | SERA-8B Q4_K_M | llama.cpp b13559 CUDA, 32K, q8_0 KV |

Only one model ran per machine at a time. The Mac and PC runs ran in parallel; all grading ran in Docker on the Mac.

## Results

![Task success per setup: HumanEval+, HumanEval, Aider and OpenCode](docs/results-success.svg)

![Speed per setup: wall time, time to first token, timeouts, prompt processing and generation](docs/results-speed.svg)

![Tokens, tool calls, invalid and failed tool calls, and unintended code changes per setup](docs/results-agent.svg)

![Memory and energy per setup: RAM, VRAM, swap, and energy per solved task](docs/results-resources.svg)

One overnight run of six setups. Model-written code only runs inside Docker (Colima) on the Mac.

- **HumanEval+** (EvalPlus): all 164 problems, thinking off, one sample, pass = base and extra tests.
- **Aider Polyglot**: a fixed 12-exercise sample (2 per language, seed 20261221), `diff` edit format, 2 tries, thinking on.
  A 2 h 10 min budget per setup cut the slow ones short: inkling did 3, PC Qwen3.6 5, Ornith 10, SERA 0.
- **OpenCode** 2.5.1: 6 Polyglot exercises (one per language) as real agent runs (read docs, edit, run tests), 12 min limit each,
  then graded with the original tests.
- Metrics come from a proxy in front of each server (`bin/proxy.py`) and a power/RAM monitor (`bin/monitor.py`).
  Mac: whole-machine power from the charger, process-tree RAM. PC: GPU power and VRAM from nvidia-smi, process RAM.

| Setup | HumanEval+ (HumanEval) | Aider polyglot pass 2 (pass 1) | Aider well-formed | OpenCode solved | Wall s/task: EvalPlus · Aider · OpenCode | TTFT s (OpenCode) | Prompt tok/s | Gen tok/s | Tokens/task: Aider · OpenCode | Tool calls/task (invalid) | Unintended changes: Aider · OpenCode | Peak RAM MB | Peak VRAM MB | Wh/solved task: Aider · OpenCode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mac-inkling | 92.1% (95.1%) | 0.0% (0.0%) | 100.0% | 5/6 | 22.0 · 503.6 · 460.2 | 4.4 | 205.9 | 33.7 | 11121 · 7629 | 5.7 (0) | 0 · 0 | 14611 | unified | – · 2.458 |
| mac-qwen36 | 92.7% (96.3%) | 33.3% (16.7%) | 100.0% | 6/6 | 3.8 · 279.5 · 118.9 | 1.5 | 363.6 | 75.0 | 17282 · 5255 | 11.5 (1) | 0 · 1 | 14647 | unified | 4.397 · 0.746 |
| mac-qwen4 | 90.9% (93.9%) | 25.0% (8.3%) | 100.0% | 4/6 | 7.6 · 400.4 · 404.7 | 2.3 | 294.2 | 56.0 | 12500 · 12380 | 14.0 (1) | 0 · 0 | 15674 | unified | 7.311 · 2.996 |
| pc-ornith | 77.4% (81.7%) | 30.0% (0.0%) | 100.0% | 3/6 | 9.8 · 370.6 · 508.4 | 0.5 | 2166.7 | 47.2 | 15184 · 19188 | 18.8 (0) | 0 · 0 | 7377 | 6471 | 38.193 · 31.225 |
| pc-qwen36 | 91.5% (97.6%) | 40.0% (20.0%) | 80.0% | 4/6 | 7.0 · 662.7 · 700.3 | 7.6 | 113.3 | 39.2 | 15221 · 7269 | 13.2 (0) | 0 · 0 | 11865 | 7185 | 23.032 · 11.745 |
| pc-sera | 80.5% (87.2%) | – (–) | – | 0/6 | 20.7 · – · 721.1 | 0.5 | – | 19.4 | – · 3814 | 11.2 (0) | – · 0 | 5756 | 6805 | – · – |

Medians: wall time, TTFT, speeds. Gen tok/s is from HumanEval+ (short prompts); prompt tok/s from Aider requests with ≥512 uncached tokens.
TTFT is only measurable on streamed requests (EvalPlus, OpenCode); Aider doesn't stream.

Aider on the exercises every setup that ran Aider reached (first 3): pc-qwen36 2/3, mac-qwen36, mac-qwen4 and Ornith 1/3, inkling 0/3.

**Mac: keep `qwen36` as the default.** It is best or tied-best on every quality measure (HumanEval+ 92.7 %, OpenCode 6/6, Aider 4/12)
and by far the fastest: 119 s per OpenCode task vs ~400–460 s for qwen4 and inkling, and the least energy per solved task (0.75 Wh).
qwen4 is close on HumanEval+ but slower and weaker as an agent (4/6). inkling is slowest (34 tok/s) and solved no Aider exercise;
use it only for its long context.

**PC: Ornith for speed, Qwen3.6 (Strata) for quality.** Qwen3.6 on Strata matches the Mac on HumanEval+ (91.5 %) and had the best Aider rate,
but it is 6× slower than the Mac (700 s per OpenCode task, 7.6 s TTFT) and 1 of its 5 Aider exercises had a malformed reply. Ornith is fastest to answer
(0.5 s TTFT, 2,200 tok/s prefill) but weaker (77 % HumanEval+, OpenCode 3/6) and draws ~118 W on the GPU, so it has the worst energy per solved task.
Keep Ornith for OpenCode subagents (short, supervised steps); for unattended whole tasks the Mac's qwen36 beats every PC setup.
**SERA-8B: drop it**: 80 % HumanEval+, 0/6 OpenCode, slowest generation (19 tok/s).

Tool calls: one invalid call each for qwen36 (of 69; a missing argument) and qwen4 (of 84; arguments that weren't JSON); none on the PC.
Unintended changes: one real case, qwen36 deleting `@Disabled` markers in a Java test file during OpenCode.

Caveats:
- Small samples (6 OpenCode, ≤12 Aider tasks): a difference of one task is noise. HumanEval+ (164) is the solid number.
- PC energy is GPU only (Windows shows no CPU power), which flatters Qwen3.6 with its CPU-offloaded experts. Mac energy is the whole machine,
  including Docker grading for both runs.
- Not counted as unintended: test files the harness rewrites itself (Aider and `npm-test.sh` un-skip tests), the C++ `CMakeLists.txt`
  that broke because of the task folder name, and build output.

## Using the models as Claude Code subagents

`agents/` has two [Claude Code subagents](https://code.claude.com/docs/en/sub-agents) that hand a task to a local model
through `opencode run` and return a short summary. Claude stays the main model; a small Haiku relay does the hand-over,
so the brief and the summary still go to Anthropic.

| Agent | Model | Use it for |
|---|---|---|
| `local-qwen` | Qwen3.6-35B-A3B on the Mac | small self-contained tasks, including code changes when the brief allows them |
| `local-ornith` | Ornith-1.5-9B on the PC | read-only: find, explain, summarise |

Setup:

1. Copy `agents/local-*.md` to `~/.claude/agents/`.
2. Merge `agents/opencode.json` into `~/.config/opencode/opencode.json`. Adjust the server addresses, the model names
   and the path of the PC's API key file. If you change the PC's address, change it in `local-ornith.md` too.
3. Start the model servers yourself; the agents only check that they answer.
4. Ask for an agent by name: "use local-ornith to explain how proxy.py works".

Give each machine one task at a time and check the result.

Read-only tasks use the OpenCode agent `readonly` from that config. OpenCode's own `plan` agent (2.5.1) blocks the edit
tool but still allows shell commands: asked to create a file, Ornith did it with `printf > file`. With `readonly` it could not.

These agents were only tried on a few small tasks. The benchmark results above come from OpenCode without the Claude relay.

## What's here

```
bin/bench.py      runs the suites for one setup (EvalPlus, OpenCode, Aider) and writes runs/SETUP/tasks.jsonl
bin/proxy.py      measuring proxy in front of the model server: TTFT, tokens, speeds, tool calls, invalid tool calls
bin/monitor.py    power and memory sampler (Mac: ioreg + footprint; PC: nvidia-smi + PowerShell over ssh)
bin/report.py     builds runs/REPORT.md and runs/report.json from the run folders
bin/chart.py      draws docs/results-*.svg: python3 bin/chart.py runs/report.json docs
bin/run-mac.sh    the overnight Mac run (uses an `llm switch|stop` helper to start models; replace with your own)
bin/run-pc.sh     the overnight PC run; pcllama, pcstrata and winps start servers on Windows over ssh
agents/           Claude Code subagents for the local models, and the OpenCode config they need
docker/Dockerfile sandbox image: Aider's benchmark image + EvalPlus + OpenCode 2.5.1
data/             sample.json (which exercises), the Polyglot sample, HumanEval+ prompts
runs/             raw results per setup: tasks, every request through the proxy, monitor samples,
                  EvalPlus samples and grades, Aider chat histories, OpenCode event logs and test logs
```

Build output (node_modules, target, build folders) was left out of `runs/`.

## Rerunning

Needs Docker (Colima on the Mac: `brew install colima && colima start`) and an OpenAI-compatible server for each model.

```bash
git clone https://github.com/Aider-AI/aider.git && cd aider && git checkout 5dc9490bb35f9729ef2c95d00a19ccd30c26339c
docker build -f benchmark/Dockerfile -t aider-benchmark .
cd .. && docker build -t llm-evals docker
```

The Polyglot sample in `data/polyglot-sample` comes from
[Aider-AI/polyglot-benchmark](https://github.com/Aider-AI/polyglot-benchmark) at `7e0611e` (exercises from
[Exercism](https://exercism.org), MIT); `data/sample.json` lists the chosen exercises (seed 20261221).

Start a model server, then point the proxy at it and run one setup:

```bash
python3 bin/proxy.py 9101 http://127.0.0.1:8081 runs/my-setup/proxy.jsonl --tag-file runs/mac.tag &
python3 bin/monitor.py mac runs/my-setup/monitor.jsonl &
python3 bin/bench.py my-setup --machine mac --model-id MODEL --context 65536 --budget-min 130
python3 bin/report.py
```

Port 9101 is the `mac` machine, 9102 the `pc` one. Settings for the PC scripts come from the environment:
`PC_HOST` (server address, default `gamingpc.local`), `PC_SSH` (`user@host` for ssh), `PC_KEY_FILE` (API key file).
`monitor.py mac` reads the server's pid from `LLM_PID_FILE`.

## License

[MIT](LICENSE) for the scripts, charts and results. Third-party benchmark content in `data/` and `runs/` keeps its own
license: the Polyglot exercises come from Exercism, the HumanEval+ prompts from
[EvalPlus](https://github.com/evalplus/evalplus) and OpenAI's [HumanEval](https://github.com/openai/human-eval).
