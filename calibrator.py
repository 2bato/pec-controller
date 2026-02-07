"""Calibration UI for ROI positioning."""

import cv2
import numpy as np
from config import (
    WINDOW_NAME,
    ROI_COLOR_LEFT,
    ROI_COLOR_RIGHT,
    ROI_COLOR_ACTIVE,
    TEXT_COLOR,
    save_calibration,
    BAR_MAX_HEIGHT,
    BLUR_SIZE,
    DIFF_THRESHOLD,
)


class Calibrator:
    def __init__(self, left_roi, right_roi, threshold):
        self.left_roi = list(left_roi)
        self.right_roi = list(right_roi)
        self.threshold = threshold
        self.dragging = None
        self.drag_offset = (0, 0)
        self.resizing = None

    def _point_in_roi(self, x, y, roi):
        rx, ry, rw, rh = roi
        return rx <= x <= rx + rw and ry <= y <= ry + rh

    def _point_in_resize_handle(self, x, y, roi):
        rx, ry, rw, rh = roi
        return rx + rw - 20 <= x <= rx + rw and ry + rh - 20 <= y <= ry + rh

    def handle_mouse(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            if self._point_in_resize_handle(x, y, self.left_roi):
                self.resizing = "left"
            elif self._point_in_resize_handle(x, y, self.right_roi):
                self.resizing = "right"
            elif self._point_in_roi(x, y, self.left_roi):
                self.dragging = "left"
                self.drag_offset = (x - self.left_roi[0], y - self.left_roi[1])
            elif self._point_in_roi(x, y, self.right_roi):
                self.dragging = "right"
                self.drag_offset = (x - self.right_roi[0], y - self.right_roi[1])
        elif event == cv2.EVENT_MOUSEMOVE:
            if self.dragging == "left":
                self.left_roi[0] = x - self.drag_offset[0]
                self.left_roi[1] = y - self.drag_offset[1]
            elif self.dragging == "right":
                self.right_roi[0] = x - self.drag_offset[0]
                self.right_roi[1] = y - self.drag_offset[1]
            elif self.resizing == "left":
                self.left_roi[2] = max(50, x - self.left_roi[0])
                self.left_roi[3] = max(50, y - self.left_roi[1])
            elif self.resizing == "right":
                self.right_roi[2] = max(50, x - self.right_roi[0])
                self.right_roi[3] = max(50, y - self.right_roi[1])
        elif event == cv2.EVENT_LBUTTONUP:
            self.dragging = None
            self.resizing = None

    def _get_roi_motion(self, thresh, roi):
        x, y, w, h = roi
        x, y = max(0, x), max(0, y)
        return np.sum(thresh[y : y + h, x : x + w])

    def draw_ui(
        self, frame, left_flex=False, right_flex=False, left_motion=0, right_motion=0
    ):
        overlay = frame.copy()
        height, width = frame.shape[:2]

        for roi, color, label, is_active in [
            (self.left_roi, ROI_COLOR_LEFT, "LEFT", left_flex),
            (self.right_roi, ROI_COLOR_RIGHT, "RIGHT", right_flex),
        ]:
            x, y, w, h = roi
            draw_color = ROI_COLOR_ACTIVE if is_active else color
            cv2.rectangle(
                overlay, (x, y), (x + w, y + h), draw_color, 3 if is_active else 2
            )
            cv2.rectangle(overlay, (x + w - 20, y + h - 20), (x + w, y + h), color, -1)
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
        max_motion = self.threshold * 3
        left_height = (
            min(BAR_MAX_HEIGHT, int((left_motion / max_motion) * BAR_MAX_HEIGHT))
            if max_motion > 0
            else 0
        )
        right_height = (
            min(BAR_MAX_HEIGHT, int((right_motion / max_motion) * BAR_MAX_HEIGHT))
            if max_motion > 0
            else 0
        )

        for bar_x, motion_height, color, is_active, label in [
            (bar_x_left, left_height, ROI_COLOR_LEFT, left_flex, "L"),
            (bar_x_right, right_height, ROI_COLOR_RIGHT, right_flex, "R"),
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
            cv2.putText(
                overlay,
                label,
                (bar_x + 12, bar_y - BAR_MAX_HEIGHT - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2,
            )
            cv2.line(
                overlay,
                (bar_x, bar_y - BAR_MAX_HEIGHT // 3),
                (bar_x + bar_width, bar_y - BAR_MAX_HEIGHT // 3),
                (0, 255, 255),
                2,
            )

        if left_flex and right_flex:
            action = "^ BOTH ^"
        elif left_flex:
            action = "< LEFT"
        elif right_flex:
            action = "RIGHT >"
        else:
            action = None

        if action:
            text_size = cv2.getTextSize(action, cv2.FONT_HERSHEY_SIMPLEX, 1.2, 3)[0]
            cv2.putText(
                overlay,
                action,
                ((width - text_size[0]) // 2, height - 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.2,
                ROI_COLOR_ACTIVE,
                3,
            )

        for i, text in enumerate(
            [
                "CALIBRATION - Flex to test",
                "Drag boxes | Drag corners to resize",
                f"[+/-] Threshold: {self.threshold}  [S] Save  [Q] Quit",
            ]
        ):
            cv2.putText(
                overlay,
                text,
                (10, 30 + i * 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                TEXT_COLOR,
                1,
            )

        return overlay

    def run(self, cap):
        cv2.namedWindow(WINDOW_NAME)
        cv2.setMouseCallback(WINDOW_NAME, self.handle_mouse)
        prev_frame = None

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.GaussianBlur(gray, (BLUR_SIZE, BLUR_SIZE), 0)

            left_flex, right_flex, left_motion, right_motion = False, False, 0, 0

            if prev_frame is not None:
                diff = cv2.absdiff(prev_frame, gray)
                thresh = cv2.threshold(diff, DIFF_THRESHOLD, 255, cv2.THRESH_BINARY)[1]
                left_motion = self._get_roi_motion(thresh, self.left_roi)
                right_motion = self._get_roi_motion(thresh, self.right_roi)
                left_flex = left_motion > self.threshold
                right_flex = right_motion > self.threshold

            prev_frame = gray
            cv2.imshow(
                WINDOW_NAME,
                self.draw_ui(frame, left_flex, right_flex, left_motion, right_motion),
            )

            key = cv2.waitKey(1) & 0xFF
            if key == ord("s"):
                save_calibration(
                    tuple(self.left_roi), tuple(self.right_roi), self.threshold
                )
                return tuple(self.left_roi), tuple(self.right_roi), self.threshold
            elif key == ord("q"):
                return None
            elif key in (ord("+"), ord("=")):
                self.threshold += 1000
            elif key == ord("-"):
                self.threshold = max(1000, self.threshold - 1000)

        return None
