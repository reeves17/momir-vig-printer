"""ESC/POS output for 58 mm thermal printers (Maikrt MC206H and similar).

Images go out as `GS v 0` raster bands: 1 bit per dot, most significant bit is
the leftmost dot, 1 = black. Each band is a self-contained command, which keeps
cheap printers with small buffers happy.

Transports:
  * SerialTransport: the real printer on the Pi's UART (/dev/serial0), via pyserial.
  * FileTransport:   append the raw bytes to a file (inspect or replay later).
PreviewPrinter skips ESC/POS entirely and saves each slip as a PNG, for running
the whole app on a computer with no printer attached.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterator, List, Optional, Tuple

from PIL import Image, ImageOps

ESC, GS, DC2 = b"\x1b", b"\x1d", b"\x12"
INIT = ESC + b"@"


def feed(lines: int) -> bytes:
    """ESC d n: print the buffer and feed n text lines (~4 mm each)."""
    return ESC + b"d" + bytes([max(0, min(255, lines))])


def heating(dots: int, time_: int, interval: int) -> bytes:
    """ESC 7 n1 n2 n3: max heating dots, heating time, heating interval (CSN-A2-family extension).

    More dots/time = darker but slower and more current. Not every printer supports it."""
    return ESC + b"7" + bytes([dots & 0xFF, time_ & 0xFF, interval & 0xFF])


def density(value: int) -> bytes:
    """DC2 # n: print density (CSN-A2-family extension). Bits 0-4 density, 5-7 break time."""
    return DC2 + b"#" + bytes([value & 0xFF])


def raster_data(img: Image.Image) -> Tuple[int, int, bytes]:
    """Return (bytes_per_row, rows, packed bits) for a black-on-white image. 1 bit = black dot."""
    img = img.convert("1", dither=Image.Dither.NONE) if img.mode != "1" else img
    if img.width % 8:
        padded = Image.new("1", ((img.width + 7) // 8 * 8, img.height), 1)
        padded.paste(img, (0, 0))
        img = padded
    inverted = ImageOps.invert(img.convert("L")).convert("1", dither=Image.Dither.NONE)
    return img.width // 8, img.height, inverted.tobytes()


def feed_dots(n: int) -> bytes:
    """ESC J n: feed paper n dot rows (n <= 255) without printing."""
    return ESC + b"J" + bytes([n])


def _band(data: bytes, wb: int, y: int, n: int, trim: bool) -> bytes:
    rows = [data[(y + i) * wb:(y + i + 1) * wb] for i in range(n)]
    w = wb
    if trim:  # GS v 0 is left-aligned, so blank bytes on the right can be dropped
        w = max((len(r.rstrip(b"\x00")) for r in rows), default=0) or 1
    header = GS + b"v0" + bytes([0, w & 0xFF, w >> 8, n & 0xFF, n >> 8])
    return header + b"".join(r[:w] for r in rows)


def raster_bands(img: Image.Image, band_rows: int = 24, compress: bool = True,
                 min_blank: int = 8) -> Iterator[Tuple[int, bytes]]:
    """Yield (rows, command) covering the image top to bottom.

    With `compress`, runs of >= `min_blank` white rows become ESC J paper feeds,
    and each GS v 0 band is trimmed to its rightmost black dot. A typical slip
    shrinks by roughly a third, which matters at 9600 baud (~1 KB/s).
    """
    wb, rows, data = raster_data(img)
    blank = [not any(data[y * wb:(y + 1) * wb]) for y in range(rows)] if compress else [False] * rows
    y = 0
    while y < rows:
        run = 0
        while y + run < rows and blank[y + run]:
            run += 1
        if run >= min_blank:
            left = run
            while left:
                k = min(255, left)
                yield k, feed_dots(k)
                left -= k
            y += run
            continue
        # inked (or short blank) stretch up to the next long blank run
        end = y + max(run, 1)
        while end < rows:
            r = 0
            while end + r < rows and blank[end + r]:
                r += 1
            if r >= min_blank:
                break
            end += max(r, 1)
        for b in range(y, end, band_rows):
            n = min(band_rows, end - b)
            yield n, _band(data, wb, b, n, compress)
        y = end


# --------------------------------------------------------------------------- transports


class SerialTransport:
    def __init__(self, port: str, baud: int):
        try:
            import serial  # pyserial
        except ImportError as e:  # pragma: no cover - only on machines without the [pi] extra
            raise RuntimeError("pyserial is not installed: pip install -e '.[pi]'") from e
        self._s = serial.Serial(port, baudrate=baud, timeout=2, write_timeout=60)

    def write(self, data: bytes) -> None:
        self._s.write(data)

    def flush(self) -> None:
        self._s.flush()  # wait until everything has left the UART

    def close(self) -> None:
        self._s.close()


class FileTransport:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self._f = open(path, "ab")

    def write(self, data: bytes) -> None:
        self._f.write(data)

    def flush(self) -> None:
        self._f.flush()

    def close(self) -> None:
        self._f.close()


class MemoryTransport:
    """Collects bytes in memory (tests)."""

    def __init__(self):
        self.data = bytearray()

    def write(self, data: bytes) -> None:
        self.data += data

    def flush(self) -> None:
        pass

    def close(self) -> None:
        pass


# --------------------------------------------------------------------------- printers


@dataclass
class PrinterSettings:
    band_rows: int = 24
    compress: bool = True                  # blank rows -> paper feeds, bands trimmed on the right
    feed_lines: int = 3                    # blank lines after each slip so it clears the tear bar
    max_rows_per_sec: float = 0            # 0 = no throttling; set when the baud rate outruns the head
    heat: Optional[Tuple[int, int, int]] = None   # e.g. (11, 120, 40); None = printer default
    density: Optional[int] = None


class EscPosPrinter:
    def __init__(self, transport, settings: PrinterSettings = PrinterSettings(), sleep=time.sleep, clock=time.monotonic):
        self.t = transport
        self.s = settings
        self._sleep, self._clock = sleep, clock
        self._setup()

    def _setup(self) -> None:
        self.t.write(INIT)
        if self.s.heat:
            self.t.write(heating(*self.s.heat))
        if self.s.density is not None:
            self.t.write(density(self.s.density))
        self.t.flush()

    def print_image(self, img: Image.Image) -> None:
        start, sent_rows = self._clock(), 0
        for rows, cmd in raster_bands(img, self.s.band_rows, self.s.compress):
            self.t.write(cmd)
            sent_rows += rows
            if self.s.max_rows_per_sec:
                ahead = sent_rows / self.s.max_rows_per_sec - (self._clock() - start)
                if ahead > 0:
                    self._sleep(ahead)
        self.t.write(feed(self.s.feed_lines))
        self.t.flush()

    def close(self) -> None:
        self.t.close()


class PreviewPrinter:
    """Saves each slip as a PNG instead of printing (for running on a computer)."""

    def __init__(self, out_dir: Path):
        self.out_dir = out_dir
        self.printed: List[Path] = []

    def print_image(self, img: Image.Image) -> None:
        self.out_dir.mkdir(parents=True, exist_ok=True)
        path = self.out_dir / f"slip-{datetime.now():%Y%m%d-%H%M%S-%f}.png"
        img.save(path)
        self.printed.append(path)

    def close(self) -> None:
        pass


def test_pattern(width: int = 384) -> Image.Image:
    """Grey ramp, fine checkerboards and solid bars for tuning heat and density."""
    from PIL import ImageDraw

    from .render import font
    img = Image.new("L", (width, 330), 255)
    d = ImageDraw.Draw(img)
    d.text((6, 4), "MOMIR PRINTER TEST", font=font(26, True), fill=0)
    d.text((6, 36), "ramp / checks / bars / text", font=font(16), fill=0)
    for x in range(width):                                  # grey ramp (dithered below)
        d.line([(x, 64), (x, 124)], fill=round(255 * x / (width - 1)))
    ramp = img.crop((0, 64, width, 125)).convert("1")       # Floyd-Steinberg
    img.paste(ramp.convert("L"), (0, 64))
    for i, size in enumerate((1, 2, 4)):                    # checkerboards
        x0 = 6 + i * 126
        for y in range(134, 194):
            for x in range(x0, x0 + 120):
                if ((x // size) + (y // size)) % 2 == 0:
                    img.putpixel((x, y), 0)
    for i in range(6):                                      # solid bars of growing width
        d.rectangle((6 + i * 62, 204, 6 + i * 62 + 4 + i * 8, 254), fill=0)
    d.text((6, 266), "The quick brown fox jumps over the lazy dog. 0123456789", font=font(14), fill=0)
    d.text((6, 290), "{T}: Add {G}. Flying, trample", font=font(20, True), fill=0)
    return img.point(lambda v: 255 if v >= 128 else 0).convert("1", dither=Image.Dither.NONE)
