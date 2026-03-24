# kos-sim

`kos-sim` is a pure-simulation backend for the [K-Scale Operating System (KOS)](https://github.com/kscalelabs/kos), using the same gRPC interface.

## Installation

```bash
pip install kos-sim
```

## Getting Started

First, start the `kos-sim` backend:

```bash
kos-sim kbot-v1
```

Then, in a separate terminal, run the example client:

```bash
python -m examples.kbot
```

You should see the simulated K-Bot move in response to the client commands.

## Rendering and GPU

The viewer uses OpenGL and can peg the GPU when the control loop runs faster than the display. To reduce load:

- **Shadows off by default:** OpenGL shadow rendering is disabled by default (much higher FPS, often vsync-limited). Use `--enable-shadows` if you want shadows.

- **Cap viewer FPS** so the renderer isn’t driven at control rate (e.g. 100 Hz):
  ```bash
  kos-sim kbot --render-max-fps 60
  ```
  Default is 60. Use `0` for no cap.

- **Resolution (video/offscreen only):** `--frame-width` and `--frame-height` (default 640×480) apply to offscreen rendering and video capture. They do **not** change the interactive viewer window size—the MuJoCo GUI creates its own window; resize it by dragging the window corner. Lowering these only helps when using `--video-output-dir` or similar.

- **Which GPU is used:** The viewer follows your display server. It uses whatever GPU is driving the display you’re on. MuJoCo/GLFW don’t support choosing the GPU in code.
  - **To run the viewer on integrated GPU** (e.g. AMD iGPU) and leave a discrete NVIDIA free: run the server with your display attached to the iGPU, or without any `__NV_PRIME_*` / `DRI_PRIME` env vars so the default (often iGPU) is used. If you still get the NVIDIA GPU, the compositor is bound to it; switching is display/driver-specific.
  - **NVIDIA PRIME offload** (`__NV_PRIME_RENDER_OFFLOAD=1` etc.) is for the case “display on iGPU, render on discrete NVIDIA”. It often fails with EGL/Wayland (`EGL: Failed to create window surface`), so it’s unreliable for this viewer.
  - **Multiple GPUs:** Use the display (or virtual display) that is tied to the GPU you want; there’s no in-app GPU selector.

## Possible Bugs

If you find that your robot is jittering on the ground, try increasing `iterations` and `ls_iterations` in your mjcf options.
```xml
<option iterations="6" ls_iterations="6">
</option>
```

Also, to clip actuator ctrl values, be sure to send a `configure_actuator` KOS command with `max_torque` set.
```python
await kos.actuator.configure_actuator(
    actuator_id=actuator.actuator_id,
    max_torque=actuator.max_torque,
)
```
