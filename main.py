#!/usr/bin/env python3
"""Pec Controller - Control games with your pecs."""

import argparse
import cv2
import sys

from config import (
    load_calibration,
    WINDOW_NAME,
    ROI_COLOR_LEFT,
    ROI_COLOR_RIGHT,
    ROI_COLOR_ACTIVE,
    TEXT_COLOR,
    BAR_MAX_HEIGHT,
    KEY_LEFT,
    KEY_RIGHT,
    KEY_UP,
)
from detector import PecDetector
from calibrator import Calibrator
from input_controller import InputController


def draw_overlay(frame, detector, left_flex, right_flex, last_key, debug_mode):
    overlay = frame.copy()
    height, width = frame.shape[:2]

    for roi, color, label, is_active in [
        (detector.left_roi, ROI_COLOR_LEFT, "L", left_flex),
        (detector.right_roi, ROI_COLOR_RIGHT, "R", right_flex),
    ]:
        x, y, w, h = roi
        draw_color = ROI_COLOR_ACTIVE if is_active else color
        cv2.rectangle(
            overlay, (x, y), (x + w, y + h), draw_color, 3 if is_active else 2
        )
        cv2.putText(
            overlay,
            label,
            (x + 10, y + 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            draw_color,
            2,
        )

    bar_width, bar_x_left, bar_x_right, bar_y = 40, 20, width - 60, height - 20
    max_motion = detector.threshold * 3
    left_height = min(
        BAR_MAX_HEIGHT, int((detector.left_motion / max_motion) * BAR_MAX_HEIGHT)
    )
    right_height = min(
        BAR_MAX_HEIGHT, int((detector.right_motion / max_motion) * BAR_MAX_HEIGHT)
    )

    for bar_x, motion_height, color, is_active in [
        (bar_x_left, left_height, ROI_COLOR_LEFT, left_flex),
        (bar_x_right, right_height, ROI_COLOR_RIGHT, right_flex),
    ]:
        cv2.rectangle(
            overlay,
            (bar_x, bar_y - BAR_MAX_HEIGHT),
            (bar_x + bar_width, bar_y),
            (50, 50, 50),
            -1,
        )
        cv2.rectangle(
            overlay,
            (bar_x, bar_y - motion_height),
            (bar_x + bar_width, bar_y),
            ROI_COLOR_ACTIVE if is_active else color,
            -1,
        )
        cv2.line(
            overlay,
            (bar_x, bar_y - BAR_MAX_HEIGHT // 3),
            (bar_x + bar_width, bar_y - BAR_MAX_HEIGHT // 3),
            (0, 255, 255),
            2,
        )

    action_map = {KEY_UP: "^ UP ^", KEY_LEFT: "< LEFT", KEY_RIGHT: "RIGHT >"}
    if last_key in action_map:
        text = action_map[last_key]
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 1.5, 3)[0]
        cv2.putText(
            overlay,
            text,
            ((width - text_size[0]) // 2, height - 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.5,
            ROI_COLOR_ACTIVE,
            3,
        )

    cv2.putText(
        overlay,
        "DEBUG" if debug_mode else "PLAY",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        TEXT_COLOR,
        2,
    )
    cv2.putText(
        overlay,
        "[C] Calibrate  [Q] Quit",
        (10, height - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        TEXT_COLOR,
        1,
    )

    return overlay


def main():
    parser = argparse.ArgumentParser(description="Control games with your pecs")
    parser.add_argument(
        "-c", "--calibrate", action="store_true", help="Calibration mode"
    )
    parser.add_argument(
        "-d", "--debug", action="store_true", help="Debug mode (no key presses)"
    )
    parser.add_argument("--camera", type=int, default=0, help="Camera index")
    args = parser.parse_args()

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        cap.release()
        print(
            f"Could not open camera {args.camera}. Check permissions or try another index with --camera.",
            file=sys.stderr,
        )
        return 1

    try:
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        left_roi, right_roi, threshold = load_calibration()
        if args.calibrate:
            Calibrator(left_roi, right_roi, threshold).run(cap)
            return 0

        detector = PecDetector(left_roi, right_roi, threshold)
        try:
            controller = InputController(enabled=not args.debug)
        except ImportError as error:
            print(f"Could not load the keyboard backend: {error}", file=sys.stderr)
            print("Run with --debug to check detection without sending keys.", file=sys.stderr)
            return 1

        last_key = None
        last_key_time = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                print(f"Could not read a frame from camera {args.camera}.", file=sys.stderr)
                return 1

            frame = cv2.flip(frame, 1)
            left_flex, right_flex, _, _ = detector.process_frame(frame)
            pressed_key = controller.handle_flex(left_flex, right_flex)

            if pressed_key:
                last_key = pressed_key
                last_key_time = cv2.getTickCount()

            if (cv2.getTickCount() - last_key_time) / cv2.getTickFrequency() > 0.3:
                last_key = None

            cv2.imshow(
                WINDOW_NAME,
                draw_overlay(
                    frame, detector, left_flex, right_flex, last_key, args.debug
                ),
            )

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("c"):
                detector.reset()
                result = Calibrator(
                    list(detector.left_roi),
                    list(detector.right_roi),
                    detector.threshold,
                ).run(cap)
                if result:
                    detector.update_rois(result[0], result[1])
                    detector.update_threshold(result[2])
                detector.reset()

    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        cv2.destroyAllWindows()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
