"""Knob input: turn to change the mana value, press to print, hold for more.

Events (put on a queue.Queue as Event objects):
  turn  value=+1 / -1   one detent clockwise / counter-clockwise
  press                 short press (< hold_s): print a random creature
  hold                  released after hold_s..off_s: reprint the last slip
  off                   released after >= off_s: shut the Pi down
  holding value=secs    while the button is held (for on-screen feedback)
  quit                  stop the app (keyboard mode only)
"""

from __future__ import annotations

import queue
import sys
import threading
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    kind: str
    value: float = 0


def classify_release(held_s: float, hold_s: float, off_s: float) -> Event:
    if held_s >= off_s:
        return Event("off")
    if held_s >= hold_s:
        return Event("hold")
    return Event("press")


class GpioKnob:
    """KY-040 on the Pi via gpiozero (CLK/DT have pull-ups on the module; SW uses the Pi's)."""

    def __init__(self, events: "queue.Queue[Event]", clk: int, dt: int, sw: int,
                 hold_s: float = 1.5, off_s: float = 5.0, reverse: bool = False):
        from gpiozero import Button, RotaryEncoder  # imported on the Pi only

        self.events, self.hold_s, self.off_s = events, hold_s, off_s
        a, b = (dt, clk) if reverse else (clk, dt)
        self.encoder = RotaryEncoder(a, b, max_steps=0, bounce_time=None)
        self.encoder.when_rotated_clockwise = lambda: events.put(Event("turn", +1))
        self.encoder.when_rotated_counter_clockwise = lambda: events.put(Event("turn", -1))
        self.button = Button(sw, pull_up=True, bounce_time=0.03, hold_time=0.5, hold_repeat=True)
        self._down_at = None
        self.button.when_pressed = self._pressed
        self.button.when_held = lambda: self._down_at and events.put(Event("holding", time.monotonic() - self._down_at))
        self.button.when_released = self._released

    def _pressed(self) -> None:
        self._down_at = time.monotonic()

    def _released(self) -> None:
        if self._down_at is None:
            return
        held = time.monotonic() - self._down_at
        self._down_at = None
        self.events.put(classify_release(held, self.hold_s, self.off_s))

    def close(self) -> None:
        self.encoder.close()
        self.button.close()


KEY_HELP = "keys: + / - (or ] / [) turn, p press (print), r hold (reprint), o long hold (off), q quit"


class KeyboardKnob:
    """Development stand-in: read single-letter commands from stdin, one per line."""

    KEYS = {"+": Event("turn", +1), "]": Event("turn", +1), "=": Event("turn", +1),
            "-": Event("turn", -1), "[": Event("turn", -1),
            "p": Event("press"), "": Event("press"), "r": Event("hold"), "o": Event("off"), "q": Event("quit")}

    def __init__(self, events: "queue.Queue[Event]", stream=sys.stdin):
        self.events, self.stream = events, stream
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self) -> None:
        for line in self.stream:
            line = line.strip().lower()
            if line and set(line) <= set("+-[]="):          # "+++" = three detents
                for ch in line:
                    self.events.put(self.KEYS[ch])
                continue
            ev = self.KEYS.get(line)
            if ev:
                self.events.put(ev)
            else:
                print(KEY_HELP, flush=True)
        self.events.put(Event("quit"))

    def close(self) -> None:
        pass
