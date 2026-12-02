# Pec Controller

Use a webcam to turn pec flexes into arrow-key presses. Left is **←**, right is **→**, both is **↑**.

## Run it

Python 3.14, [uv](https://docs.astral.sh/uv/getting-started/installation/), and a webcam.

```sh
git clone https://github.com/2bato/pec-controller.git
cd pec-controller
uv sync --locked
uv run main.py --calibrate
```

Drag the boxes into place, adjust the threshold with **+** or **−**, then press **S** to save. Run `uv run main.py --debug` to see which keys would fire. Drop `--debug` and focus the game to play. **C** recalibrates and **Q** quits from the camera window.

OpenCV compares consecutive frames inside the two boxes. Camera shake counts as motion too, so keep the webcam still.

Use `--camera 1` for another camera. On macOS, check Camera permissions if the preview fails and Accessibility permissions if the keys do nothing.
