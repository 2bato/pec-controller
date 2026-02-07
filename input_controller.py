"""Keyboard input with debouncing."""

import time
from pynput.keyboard import Controller, Key
from config import KEY_LEFT, KEY_RIGHT, KEY_UP, DEBOUNCE_TIME, COOLDOWN_TIME


class InputController:
    KEY_MAP = {
        "left": Key.left,
        "right": Key.right,
        "up": Key.up,
        "down": Key.down,
        "space": Key.space,
    }

    def __init__(self, enabled=True):
        self.keyboard = Controller()
        self.enabled = enabled
        self.last_press_time = 0
        self.last_key = None
        self.cooldown_until = 0

    def press_key(self, key_name):
        current_time = time.time()
        if current_time < self.cooldown_until:
            return False
        if (
            self.last_key == key_name
            and current_time - self.last_press_time < DEBOUNCE_TIME
        ):
            return False

        if self.enabled:
            key = self.KEY_MAP.get(key_name, key_name)
            self.keyboard.press(key)
            self.keyboard.release(key)

        self.last_press_time = current_time
        self.last_key = key_name
        self.cooldown_until = current_time + COOLDOWN_TIME
        return True

    def handle_flex(self, left_flex, right_flex):
        if left_flex and right_flex:
            return KEY_UP if self.press_key(KEY_UP) else None
        elif left_flex:
            return KEY_LEFT if self.press_key(KEY_LEFT) else None
        elif right_flex:
            return KEY_RIGHT if self.press_key(KEY_RIGHT) else None
        return None
