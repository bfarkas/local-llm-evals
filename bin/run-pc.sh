#!/bin/zsh
# Overnight: benchmark the three PC setups one after another, then leave Ornith serving (OpenCode's subagent model).
cd "${0:A:h}/.."; B=bin
one() {  # setup model-id start-command...
  local setup=$1 id=$2; shift 2
  "$@" || { echo "$(date +%T) $setup: server failed to start"; return; }
  mkdir -p runs/$setup
  python3 $B/proxy.py 9102 http://${PC_HOST:-gamingpc.local}:8081 runs/$setup/proxy.jsonl --key-file ${PC_KEY_FILE:-$HOME/.config/llm-evals/pc.key} --tag-file runs/pc.tag & local px=$!
  python3 $B/monitor.py pc runs/$setup/monitor.jsonl & local mo=$!
  sleep 2
  python3 $B/bench.py $setup --machine pc --model-id $id --context 32768 --budget-min 130 ${=SUITES:+--suites $SUITES} ${=LIMIT:+--limit $LIMIT}
  kill $px $mo; pkill -f "monitor.py pc runs/$setup"
}
one pc-ornith ornith-1.5-9b $B/pcllama Ornith-1.5-9B-Q4_K_M.gguf ornith-1.5-9b -c 32768 -ctk q8_0 -ctv q8_0
one pc-qwen36 qwen3.6-35b-a3b-custom-qwen3-6-ud-q2-k-xl $B/pcstrata
one pc-sera   sera-8b       $B/pcllama allenai_SERA-8B-Q4_K_M.gguf sera-8b -c 32768 -ctk q8_0 -ctv q8_0
$B/pcllama Ornith-1.5-9B-Q4_K_M.gguf ornith-1.5-9b -c 32768 -ctk q8_0 -ctv q8_0
echo "$(date +%T) PC DONE"
