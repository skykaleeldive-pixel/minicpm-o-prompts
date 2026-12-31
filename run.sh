#!/bin/bash
set -eo pipefail
source "$(dirname "$0")/env.sh"
umask 077
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 OMNI_TTS_RETRY_FIRST=1 OMNI_O5_EAGER_PCM=1 OMP_NUM_THREADS=8
model="$PWD/models/MiniCPM-o-5_5-Q4_K_M.gguf"
test -f "$model" || { echo "Missing verified Q4 model"; exit 1; }
./build/bin/llama-omni-server -m "$model" --host 127.0.0.1 --port 19095 -ngl 99 -ncmoe "${CPU_MOE:-34}" -t 8 -tb 12 -c 8192 -b 512 -ub 256 >engine.log 2>&1 &
pid=$!
trap 'kill "$pid" "${ui:-$pid}" 2>/dev/null || true' EXIT
if [ "${ENGINE_ONLY:-0}" = 0 ];then
 python server.py >ui.log 2>&1 &
 ui=$!
 echo 'Open http://127.0.0.1:8765'
fi
wait -n
