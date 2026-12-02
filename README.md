# Pec Controller

Use a webcam to turn pec flexes into arrow-key presses in a game. OpenCV measures motion in two regions you calibrate, then the app maps each detected flex to a key.

## Quick start

Requires Python 3.14, [uv](https://docs.astral.sh/uv/getting-started/installation/), and a webcam.

~~~sh
git clone https://github.com/2bato/pec-controller.git
cd pec-controller
uv sync --locked
uv run main.py --calibrate
~~~

1. Drag a box over each pec and resize the boxes by dragging their corners. Use **+** and **−** to tune sensitivity. Press **S** to save or **Q** to cancel.
2. Run `uv run main.py --debug` and flex to check the motion bars and predicted keys. Debug mode sends no key presses.
3. Run `uv run main.py`, then put the game window in focus.

## Controls

| Flex | Key |
| --- | --- |
| Left | Left arrow |
| Right | Right arrow |
| Both | Up arrow |

In the camera window, press **C** to recalibrate or **Q** to quit. Calibration is stored locally in the ignored `calibration.json` file.

## Troubleshooting

- Try `uv run main.py --camera 1` if the default camera is unavailable. Pass the same index when calibrating.
- Use steady lighting and keep the camera pointed at your chest. Increase the threshold if incidental motion triggers keys, or lower it if flexes go undetected.
- On macOS, allow camera access for the terminal. If detection works in debug mode but play mode cannot send keys, check Accessibility permissions for the terminal.
