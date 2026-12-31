# Local installation request

Extend the MiniCPM-o 5.5 local installation to implement a complete multimodal AI assistant.

All four capabilities are mandatory implementation targets:

1. Live microphone input and native audio understanding.
2. Native speech generation and speaker output.
3. Live webcam streaming and visual understanding.
4. Live desktop, application window and browser screen sharing.

Use the official MiniCPM-o multimodal components and llama.cpp-omni wherever compatible.

Configure a local browser-based interface with:

- Start/stop microphone button.
- Enable/disable camera button.
- Start/stop screen sharing button.
- Voice response toggle.
- Text conversation panel.
- Half-duplex and full-duplex conversation modes where supported.
- GPU and RAM utilization monitoring.

Ensure compatibility with Ubuntu Wayland, PipeWire and browser screen-capture permissions.

Optimize the deployment for my Intel Core Ultra 9 185H, 64 GB RAM and NVIDIA RTX 4000 Ada 12 GB GPU.

Test each modality individually before testing simultaneous multimodal interaction.

Measure latency, memory consumption, audio response quality and video processing speed.

Keep inference local and offline after downloading the required model files.

Do not use paid cloud APIs or install unnecessary AI models.

If native full-duplex operation is too slow, implement half-duplex operation as a fallback.

Do not mark any feature as completed until it has passed an actual functional test on my laptop.
