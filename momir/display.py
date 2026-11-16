"""Six-digit seven-segment display (TM1637), plus a console stand-in for development.

The TM1637 speaks a two-wire protocol that looks like I2C but isn't: start,
bytes sent least-significant bit first, a ninth clock for the chip's ACK, stop.
We never read the ACK; DIO is held low during that clock so the Pi's push-pull
output never fights the chip pulling the line down.

Six-digit TM1637 boards wire their digits out of order. The common layout is
positions 2,1,0,5,4,3 (left to right); run `momir display-test` and adjust
`digit_order` in the config if "123456" shows scrambled.
"""

from __future__ import annotations

import sys
import time
from typing import Callable, List, Sequence

#   --a--
#  f     b
#   --g--
#  e     c
#   --d--   (bit 7 = decimal point)
SEGMENTS = {
    "0": 0x3F, "1": 0x06, "2": 0x5B, "3": 0x4F, "4": 0x66, "5": 0x6D, "6": 0x7D, "7": 0x07,
    "8": 0x7F, "9": 0x6F, "A": 0x77, "B": 0x7C, "C": 0x39, "D": 0x5E, "E": 0x79, "F": 0x71,
    "G": 0x3D, "H": 0x76, "I": 0x30, "J": 0x1E, "L": 0x38, "N": 0x54, "O": 0x5C, "P": 0x73,
    "R": 0x50, "S": 0x6D, "T": 0x78, "U": 0x3E, "Y": 0x6E, "-": 0x40, "_": 0x08, " ": 0x00,
}
WIDTH = 6


def encode(text: str, width: int = WIDTH) -> List[int]:
    """Text -> segment bytes, right-aligned to `width`. A '.' lights the previous digit's point."""
    out: List[int] = []
    for ch in text.upper():
        if ch == "." and out:
            out[-1] |= 0x80
        else:
            out.append(SEGMENTS.get(ch, 0x00))
    out = out[-width:]
    return [0] * (width - len(out)) + out


def mv_text(mv: int, pool: int) -> str:
    """'MM.CCCC' on six digits: mana value, a decimal point as separator, pool size ('--' if empty)."""
    return f"{mv:>2}." + (f"{pool:>4}" if pool else "  --")


class ConsoleDisplay:
    """Prints what the display would show (development without hardware)."""

    def __init__(self, stream=sys.stdout):
        self.stream = stream
        self.text = ""

    def show(self, text: str) -> None:
        self.text = text
        print(f"[display] {text:>7}", file=self.stream, flush=True)

    def close(self) -> None:
        pass


class TM1637:
    CMD_DATA_AUTO = 0x40
    CMD_ADDR0 = 0xC0
    CMD_DISPLAY_ON = 0x88

    def __init__(self, clk_pin, dio_pin, brightness: int = 4,
                 digit_order: Sequence[int] = (2, 1, 0, 5, 4, 3), delay: Callable[[], None] = None):
        """clk_pin / dio_pin: objects with on() / off() (gpiozero DigitalOutputDevice or test fakes)."""
        self.clk, self.dio = clk_pin, dio_pin
        self.brightness = max(0, min(7, brightness))
        self.order = list(digit_order)
        self._delay = delay or (lambda: time.sleep(0.00005))
        self.text = ""
        self.clk.on()
        self.dio.on()

    # -- wire protocol
    def _start(self) -> None:
        self.dio.on(); self.clk.on(); self._delay()
        self.dio.off(); self._delay()

    def _stop(self) -> None:
        self.clk.off(); self.dio.off(); self._delay()
        self.clk.on(); self._delay()
        self.dio.on(); self._delay()

    def _byte(self, b: int) -> None:
        for i in range(8):
            self.clk.off()
            (self.dio.on if (b >> i) & 1 else self.dio.off)()
            self._delay()
            self.clk.on(); self._delay()
        self.clk.off(); self.dio.off(); self._delay()   # ACK clock with DIO held low
        self.clk.on(); self._delay()
        self.clk.off(); self._delay()

    def write_raw(self, segs: Sequence[int]) -> None:
        """segs are left-to-right; mapped onto the board's digit positions."""
        frame = [0] * len(self.order)
        for i, pos in enumerate(self.order):
            frame[pos] = segs[i]
        self._start(); self._byte(self.CMD_DATA_AUTO); self._stop()
        self._start(); self._byte(self.CMD_ADDR0)
        for b in frame:
            self._byte(b)
        self._stop()
        self._start(); self._byte(self.CMD_DISPLAY_ON | self.brightness); self._stop()

    def show(self, text: str) -> None:
        self.text = text
        self.write_raw(encode(text, len(self.order)))

    def close(self) -> None:
        self.write_raw([0] * len(self.order))


def gpio_tm1637(clk: int, dio: int, brightness: int, digit_order: Sequence[int]) -> TM1637:
    from gpiozero import DigitalOutputDevice  # imported on the Pi only
    return TM1637(DigitalOutputDevice(clk), DigitalOutputDevice(dio), brightness, digit_order)
