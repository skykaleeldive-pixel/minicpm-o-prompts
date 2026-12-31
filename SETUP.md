# Rebuilding the local assistant

The source snapshot targets Ubuntu x86-64 with an Ada GPU. The original laptop used a locally assembled CUDA toolkit and compiler. This portable copy also accepts a complete CUDA toolkit through CUDA_PATH and GCC through CC and CXX. A fresh build on another machine has not been tested.

Install Git, curl, Python 3.13 with venv, GCC/G++, OpenMP, CMake, Ninja, a compatible NVIDIA driver and CUDA toolkit. Camera and audio tests use GStreamer with libcamera, the Mesa EGL vendor file, PipeWire tools and libespeak-ng. Use Chromium on Wayland.

From the checkout root, use an empty engine directory and set CUDA_PATH to your toolkit location.

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
git clone https://github.com/tc-mb/llama.cpp-omni.git engine
git -C engine checkout --detach 47bc1885be04786a5bc4f117a7dc3ad9961eeb0b
git -C engine apply --check ../mixed-input.patch
git -C engine apply ../mixed-input.patch
ln -s engine/tools tools
export CUDA_PATH=/usr/local/cuda
bash build.sh
.venv/bin/python download.py
./run.sh
```

Check for ten verified files before launching. The downloader retrieves only the Q4_K_M model and its nine companion files. Keep the toolkit environment when restarting. Open http://127.0.0.1:8765/ and use half-duplex. See README.md for the original CUDA compatibility notes. The upstream engine license is reproduced in ENGINE-LICENSE. The model is distributed separately under its upstream terms.
