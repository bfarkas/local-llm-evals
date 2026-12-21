#!/bin/zsh
# Overnight: benchmark the three Mac setups one after another (one model at a time), then stop the model.
cd "${0:A:h}/.."; B=bin; LLM=${LLM:-llm}
one() {  # setup llm-key model-id
  local setup=$1 key=$2 id=$3
  $LLM switch $key || { echo "$(date +%T) $setup: server failed to start"; return; }
  mkdir -p runs/$setup
  python3 $B/proxy.py 9101 http://127.0.0.1:8081 runs/$setup/proxy.jsonl --tag-file runs/mac.tag & local px=$!
  python3 $B/monitor.py mac runs/$setup/monitor.jsonl & local mo=$!
  sleep 2
  python3 $B/bench.py $setup --machine mac --model-id $id --context 65536 --budget-min 130 ${=SUITES:+--suites $SUITES} ${=LIMIT:+--limit $LIMIT}
  kill $px $mo
}
one mac-qwen36  qwen36  qwen36
one mac-qwen4   qwen4   qwen4-35b-a3b
one mac-inkling inkling inkling
$LLM stop
echo "$(date +%T) MAC DONE"
