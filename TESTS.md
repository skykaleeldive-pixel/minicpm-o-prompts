# Laptop checks · December 31, 2026

Ubuntu 26.04.1 Wayland, PipeWire 1.6.2, Core Ultra 9 185H, 61 GiB usable RAM, NVIDIA RTX 4000 Ada 12,282 MiB. All ten GGUF files verified. Backend probes use the loopback WebSocket. Times are single observations from input submission, excluding capture, initial model load and browser overhead. Bench playback occurs after collecting PCM. The browser schedules chunks as they arrive.

| Probe | Observation |
|---|---|
| Native audio fixture | 7 + 8 answered correctly in 0.652 s |
| Speaker to hardware microphone to model | 15 in 1.182 s |
| Speech | First PCM 2.179 s, 2.76 s generated, −23.51 dBFS RMS, zero clipping. PipeWire playback exited successfully. Listening quality unscored. |
| Webcam | 640 × 480. Captured real scene and generated a description. Red test rectangle over captured image recognized correctly. |
| Combined | Spoken question captured through hardware mic about a red marker on a webcam frame. Correct English reply. First text 3.861 s, first PCM 4.089 s, turn 7.32 s. 3.48 s audio at −22.44 dBFS RMS, no clipping. Camera 16.89 fps including startup, vision encoding 23.69 ms for one frame. Capture and question were staged sequentially for one inference request. |
| Memory | 10,056 MiB GPU in use system-wide after combined request. Engine RSS 20,247,628 KiB including mapped weights. |
| Full-duplex | Audio units processed under 1 s each, native output returned but unrelated answer. Experimental only. Automatic lag fallback unverified. |
| Browser | Chromium requested UI, JS, audio worklet, stats and camera. Complete browser interaction, permission picker, tab/window/desktop capture, screen understanding and all-source simultaneous use unverified. |

The mixed-input change in mixed-input.patch is already applied to the local engine. The tools symlink supplies the original reference voice. Use half-duplex. Reload the page after changing app.js.
