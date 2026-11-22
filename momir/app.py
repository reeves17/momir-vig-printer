"""The Momir box: knob in, slips out.

    turn          change mana value (0-16); display shows "MV.POOL", e.g. " 3.4533"
    turn below 0  the pool screen: shows bOtH / SErIUS / FUnnY; each further
                  click down (or a press) switches to the next pool, and turning
                  back up returns to MV 0 drawing from the chosen pool
    hold ~2 s on the pool screen
                  print a status slip: Wi-Fi, address, power, read-only mode,
                  code and card data (display shows "StAt" while held)
    press         roll a random creature with that MV and print it
    hold ~2 s     reprint the last slip (someone lost theirs)
    hold ~5 s     shut the Pi down (display shows "OFF")

Printing runs on a worker thread so the knob stays responsive; presses during a
print, or within `lockout_s` of the last one, are ignored (no double prints).
"""

from __future__ import annotations

import logging
import queue
import secrets
import subprocess
import threading
import time
from typing import Callable, List, Optional

from PIL import Image

from . import render, status
from .art import art_key
from .controls import Event
from .db import MAX_MV, POOL_MODES, CardDB, pool_mode
from .display import mv_text

log = logging.getLogger("momir")

POOL_SCREEN = -1   # knob position below MV 0
POOL_LABEL = {"both": "bOtH", "serious": "SErIUS", "funny": "FUnnY"}


class MomirApp:
    def __init__(self, db: CardDB, printer, display, *, start_mv: int = 3, pool="both",
                 art: bool = True, fixed_length: bool = True, lockout_s: float = 2.0,
                 hold_s: float = 1.5, off_s: float = 5.0,
                 shutdown: Optional[Callable[[], None]] = None, rng=None, baud: Optional[int] = None,
                 status_slip: Optional[Callable[["MomirApp"], Image.Image]] = None,
                 clock: Callable[[], float] = time.monotonic, threaded: bool = True):
        self.db, self.printer, self.display = db, printer, display
        self.pool, self.art, self.fixed_length = pool_mode(pool), art, fixed_length
        self.lockout_s, self.hold_s, self.off_s = lockout_s, hold_s, off_s
        self.shutdown = shutdown or (lambda: None)
        self.baud = baud
        self.status_slip = status_slip or default_status_slip
        self.rng = rng or secrets.SystemRandom()
        self.clock, self.threaded = clock, threaded
        self.counts = db.counts(self.pool)
        self.mv = max(0, min(MAX_MV, start_mv))
        self.last_slip: Optional[Image.Image] = None
        self.last_name: Optional[str] = None
        self.busy = False
        self._last_print_at = -1e9
        self._lock = threading.Lock()
        self.history: List[str] = []
        self.running = True
        self.shutting_down = False
        self.refresh()

    # ------------------------------------------------------------------ display
    def refresh(self) -> None:
        if self.busy:
            return
        if self.mv == POOL_SCREEN:
            self.display.show(POOL_LABEL[self.pool])
        else:
            self.display.show(mv_text(self.mv, self.counts.get(self.mv, 0)))

    def next_pool(self) -> None:
        self.pool = POOL_MODES[(POOL_MODES.index(self.pool) + 1) % len(POOL_MODES)]
        self.counts = self.db.counts(self.pool)
        log.info("pool -> %s", self.pool)

    def turn(self, steps: int) -> None:
        for _ in range(abs(steps)):
            if steps < 0 and self.mv == POOL_SCREEN:
                self.next_pool()
            else:
                self.mv = max(POOL_SCREEN, min(MAX_MV, self.mv + (1 if steps > 0 else -1)))
        self.refresh()

    # ------------------------------------------------------------------ events
    def handle(self, ev: Event) -> None:
        if ev.kind == "turn":
            self.turn(int(ev.value))
        elif ev.kind == "press":
            if self.mv == POOL_SCREEN:
                self.next_pool()
                self.refresh()
            else:
                self.print_random()
        elif ev.kind == "hold":
            if self.mv == POOL_SCREEN:
                self.print_status()
            else:
                self.reprint()
        elif ev.kind == "holding":
            if not self.busy and ev.value >= self.hold_s:
                held = "StAt" if self.mv == POOL_SCREEN else "rEPr"
                self.display.show(" OFF" if ev.value >= self.off_s else held)
        elif ev.kind == "off":
            self.display.show(" OFF")
            log.info("shutting down")
            self.running = False
            self.shutting_down = True
            self.shutdown()
        elif ev.kind == "quit":
            self.running = False

    def run(self, events: "queue.Queue[Event]") -> None:
        while self.running:
            try:
                ev = events.get(timeout=0.5)
            except queue.Empty:
                continue
            self.handle(ev)

    # ------------------------------------------------------------------ printing
    def _may_print(self) -> bool:
        if self.busy:
            return False
        return self.clock() - self._last_print_at >= self.lockout_s

    def print_random(self) -> None:
        if not self._may_print():
            log.info("press ignored (busy or within lockout)")
            return
        card = self.db.roll(self.mv, self.rng, self.pool)
        if card is None:
            slip, name = render.render_no_creature(self.mv, self.fixed_length), f"(no creature at MV {self.mv})"
        else:
            art = render.load_art(art_key(card)) if self.art else None
            pool = self.counts.get(self.mv, 0)
            slip, name = render.render_card(card, art, pool, self.fixed_length), card["name"]
        log.info("MV %d -> %s", self.mv, name)
        self.history.append(name)
        self.last_slip, self.last_name = slip, name
        self._send(slip)

    def reprint(self) -> None:
        if self.last_slip is None:
            self.refresh()
            return
        if not self._may_print():
            return
        log.info("reprint %s", self.last_name)
        self._send(self.last_slip)

    def print_status(self) -> None:
        """The health report slip; doesn't replace the slip a reprint would print."""
        if not self._may_print():
            return
        try:
            slip = self.status_slip(self)
        except Exception:
            log.exception("status slip failed")
            self.display.show(" Err")
            return
        log.info("status slip")
        self._send(slip)

    def _send(self, slip: Image.Image) -> None:
        self.busy = True
        self._last_print_at = self.clock()
        self.display.show("PrInt")
        if self.threaded:
            threading.Thread(target=self._print_job, args=(slip,), daemon=True).start()
        else:
            self._print_job(slip)

    def _print_job(self, slip: Image.Image) -> None:
        try:
            with self._lock:
                self.printer.print_image(slip)
        except Exception:
            log.exception("print failed")
            self.busy = False
            self.display.show(" Err")
            return
        self.busy = False
        self._last_print_at = self.clock()      # lockout counts from the end of printing
        self.refresh()


def default_status_slip(app: "MomirApp") -> Image.Image:
    clock, sections = status.gather(app.db, app.pool, app.baud)
    return render.render_status(clock, sections)


def system_shutdown(command: List[str]) -> Callable[[], None]:
    def go() -> None:
        time.sleep(1.0)  # let the display show OFF
        subprocess.run(command, check=False)
    return go
