# MiniCPM-o 5.5 on the Precision 5690

[Laptop guide with local links, loopback addresses and troubleshooting](DOCUMENTATION.html) · [Prompt library](PROMPTS.md)

[Deployment request](DEPLOYMENT.md) · [Build instructions](SETUP.md) · [Security](SECURITY.md) · [Test results and limitations](TESTS.md)

After setup, from this directory run `./run.sh` and open http://127.0.0.1:8765 in Chromium. Ctrl+C stops the servers. The engine listens on 127.0.0.1:19095 and loads on the first request. Use one tab at a time. Mode or voice changes restart the model session. Give the engine time to initialize before speaking.

* Half-duplex waits for a short pause or Stop microphone and sends up to 15 seconds of speech per turn. The latest visual frame accompanies typed and spoken turns. The engine maintains context for the current session. Changing modes or voice settings resets model context.
* In full-duplex, start the mic for one-second units. If processing falls behind, the client switches to half-duplex and discards queued audio. Typing switches to half-duplex. Use headphones for duplex.
* Camera uses an explicit local libcamera switch with a process-local Mesa EGL override for the IPU6 sensor. Uncheck the option before enabling the camera for Chromium's camera picker. Share screen always uses the Chromium/Wayland permission picker. Both sources appear side by side in one model input. End session stops capture and clears the visible conversation.
* Local inference needs no cloud service. The engine is a single-user development server. Keep its loopback port private and close untrusted web pages during use. The engine can create local diagnostic logs and temporary media. Treat engine.log as private.

## Files

The runtime in engine/ is tc-mb/llama.cpp-omni commit 47bc1885be04786a5bc4f117a7dc3ad9961eeb0b. The NVIDIA toolkit and GCC are local to .venv/ and deps/. build.sh rebuilds the server for sm_89. The local CUDA 13.0 math_functions.h has noexcept on rsqrt and rsqrtf for Ubuntu 26.04 glibc compatibility. Reinstalling the toolkit may reset this change.

weights.json pins the OpenBMB release and SHA-256 digests. python3 download.py verifies files and resumes missing downloads. Do not run it concurrently with parallel.py. Re-running inference does not run either downloader.

Run `.venv/bin/python bench.py CASE` with the UI idle and the engine running. Cases are text, audio (local eSpeak arithmetic fixture), mic (plays the fixture through the speaker and captures the microphone), speech (plays native output), camera, video (same captured frame repeated to time prefill), duplex, marker (red rectangle over a camera frame) and combined (a spoken question about that marker). Probe output includes replies and timing. Audio levels and clipping are signal checks only. Do not use them as intelligibility scores.
