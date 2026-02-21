"""Configuration for pec controller."""

import json
import os

CALIBRATION_FILE = "calibration.json"

DEFAULT_LEFT_ROI = (50, 150, 200, 200)
DEFAULT_RIGHT_ROI = (390, 150, 200, 200)

MOTION_THRESHOLD = 40000
BLUR_SIZE = 21
DIFF_THRESHOLD = 25

DEBOUNCE_TIME = 0.15
COOLDOWN_TIME = 0.3

KEY_LEFT = "left"
KEY_RIGHT = "right"
KEY_UP = "up"

WINDOW_NAME = "Pec Controller"
ROI_COLOR_LEFT = (255, 100, 100)
ROI_COLOR_RIGHT = (100, 100, 255)
ROI_COLOR_ACTIVE = (0, 255, 0)
TEXT_COLOR = (255, 255, 255)
BAR_MAX_HEIGHT = 100


def load_calibration():
    if os.path.exists(CALIBRATION_FILE):
        try:
            with open(CALIBRATION_FILE, "r") as f:
                data = json.load(f)
                return (
                    tuple(data.get("left_roi", DEFAULT_LEFT_ROI)),
                    tuple(data.get("right_roi", DEFAULT_RIGHT_ROI)),
                    data.get("threshold", MOTION_THRESHOLD),
                )
        except (json.JSONDecodeError, KeyError):
            pass
    return DEFAULT_LEFT_ROI, DEFAULT_RIGHT_ROI, MOTION_THRESHOLD


def save_calibration(left_roi, right_roi, threshold):
    with open(CALIBRATION_FILE, "w") as f:
        json.dump(
            {"left_roi": left_roi, "right_roi": right_roi, "threshold": threshold},
            f,
            indent=2,
        )
