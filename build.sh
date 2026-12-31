#!/bin/bash
set -eo pipefail
source "$(dirname "$0")/env.sh"
cmake -DOpenMP_gomp_LIBRARY=/usr/lib/x86_64-linux-gnu/libgomp.so.1 -S engine -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=89 -DLLAMA_BUILD_UI=OFF -DLLAMA_OPENSSL=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DGGML_CUDA_FA_ALL_QUANTS=OFF -DCUDAToolkit_ROOT="$CUDA_PATH"
cmake --build build --target llama-omni-server -j 10
