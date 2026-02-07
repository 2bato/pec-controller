"""Pec flex detection using frame differencing."""

import cv2
import numpy as np
import time
from config import BLUR_SIZE, DIFF_THRESHOLD

BOTH_FLEX_WINDOW = 0.2


class PecDetector:
    def __init__(self, left_roi, right_roi, threshold):
        self.left_roi = left_roi
        self.right_roi = right_roi
        self.threshold = threshold
        self.prev_frame = None
        self.left_motion = 0
        self.right_motion = 0
        self.left_flex_time = 0
        self.right_flex_time = 0

    def update_rois(self, left_roi, right_roi):
        self.left_roi = left_roi
        self.right_roi = right_roi

    def update_threshold(self, threshold):
        self.threshold = threshold

    def _get_roi_motion(self, thresh, roi):
        x, y, w, h = roi
        return np.sum(thresh[y : y + h, x : x + w])

    def process_frame(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (BLUR_SIZE, BLUR_SIZE), 0)

        if self.prev_frame is None:
            self.prev_frame = gray
            return False, False, 0, 0

        diff = cv2.absdiff(self.prev_frame, gray)
        thresh = cv2.threshold(diff, DIFF_THRESHOLD, 255, cv2.THRESH_BINARY)[1]

        self.left_motion = self._get_roi_motion(thresh, self.left_roi)
        self.right_motion = self._get_roi_motion(thresh, self.right_roi)
        self.prev_frame = gray

        left_flex_now = self.left_motion > self.threshold
        right_flex_now = self.right_motion > self.threshold
        current_time = time.time()

        if left_flex_now:
            self.left_flex_time = current_time
        if right_flex_now:
            self.right_flex_time = current_time

        left_recent = (current_time - self.left_flex_time) < BOTH_FLEX_WINDOW
        right_recent = (current_time - self.right_flex_time) < BOTH_FLEX_WINDOW

        if left_recent and right_recent:
            return True, True, self.left_motion, self.right_motion
        return left_flex_now, right_flex_now, self.left_motion, self.right_motion

    def reset(self):
        self.prev_frame = None
        self.left_motion = 0
        self.right_motion = 0
        self.left_flex_time = 0
        self.right_flex_time = 0
