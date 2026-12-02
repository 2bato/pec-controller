# Pec Controller

Use a webcam to turn pec flexes into arrow keys. Left sends **←**, right sends **→**, and both together send **↑**.

## Run locally

Requires Python 3.14, [uv](https://docs.astral.sh/uv/getting-started/installation/), and a webcam.

```sh
git clone https://github.com/2bato/pec-controller.git
cd pec-controller
uv sync --locked
uv run main.py --calibrate
```

1. Drag and resize a box over each pec. Adjust the threshold with **+** or **−**, then press **S** to save.
2. Run `uv run main.py --debug`. Check the motion bars and key indicator before enabling input.
3. Run `uv run main.py` and focus your game window.

Press **C** in the camera window to recalibrate or **Q** to quit. Add `--camera 1` to any command to select a different camera.

## How it works

[The detector](detector.py) blurs grayscale frames and measures how many pixels changed inside each box. [The keyboard controller](input_controller.py) adds a cooldown between key presses. Debug mode shows which keys would fire and sends none.

Keep the camera still and use steady lighting. Raise the threshold if unrelated movement triggers keys. On macOS, check Camera permissions if the preview fails and Accessibility permissions if debug detects flexes but the game receives no input.
