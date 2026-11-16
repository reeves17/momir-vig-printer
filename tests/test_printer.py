from PIL import Image, ImageChops, ImageDraw

from momir.printer import (ESC, GS, INIT, EscPosPrinter, MemoryTransport, PrinterSettings, feed, heating,
                           raster_bands, raster_data)
from momir.printer import test_pattern as make_test_pattern


def test_black_pixel_is_msb_one_bit():
    img = Image.new("1", (16, 1), 1)      # white
    img.putpixel((0, 0), 0)               # leftmost dot black
    img.putpixel((15, 0), 0)              # rightmost dot black
    wb, rows, data = raster_data(img)
    assert (wb, rows) == (2, 1)
    assert data == bytes([0b10000000, 0b00000001])


def test_width_padded_to_whole_bytes():
    wb, rows, data = raster_data(Image.new("1", (10, 3), 0))
    assert wb == 2 and rows == 3
    assert data[0] == 0xFF and data[1] == 0b11000000   # padding is white


def test_bands_split_rows_with_gs_v_0_headers():
    img = Image.new("1", (384, 50), 0)            # solid black: nothing to compress
    bands = list(raster_bands(img, band_rows=24))
    assert [n for n, _ in bands] == [24, 24, 2]
    n, cmd = bands[0]
    assert cmd[:8] == GS + b"v0" + bytes([0, 48, 0, 24, 0])
    assert len(cmd) == 8 + 48 * 24


def test_printer_sends_init_bands_and_feed():
    t = MemoryTransport()
    p = EscPosPrinter(t, PrinterSettings(band_rows=100, feed_lines=4, heat=(11, 120, 40)))
    p.print_image(Image.new("1", (384, 10), 0))
    data = bytes(t.data)
    assert data.startswith(INIT + heating(11, 120, 40))
    assert GS + b"v0" in data
    assert data.endswith(feed(4))


def test_throttle_sleeps_when_ahead_of_print_speed():
    slept = []
    t = MemoryTransport()
    p = EscPosPrinter(t, PrinterSettings(band_rows=100, max_rows_per_sec=100, compress=False),
                      sleep=slept.append, clock=lambda: 0.0)
    p.print_image(Image.new("1", (384, 300), 1))
    assert slept == [1.0, 2.0, 3.0]    # clock frozen: always ahead by rows sent / speed


def test_test_pattern_is_printer_width():
    img = make_test_pattern()
    assert img.mode == "1" and img.width == 384


def decode(img, **kw):
    """Replay the command stream onto paper, to prove compression is lossless."""
    wb, rows, _ = raster_data(img)
    out, y = Image.new("1", (wb * 8, rows), 1), 0
    for n, cmd in raster_bands(img, **kw):
        if cmd[:2] == ESC + b"J":
            y += cmd[2]
            continue
        w, payload = cmd[4] | cmd[5] << 8, cmd[8:]
        for i in range(n):
            for bx, byte in enumerate(payload[i * w:(i + 1) * w]):
                for bit in range(8):
                    if byte >> (7 - bit) & 1:
                        out.putpixel((bx * 8 + bit, y + i), 0)
        y += n
    return out, y


def test_compression_is_lossless_and_smaller():
    img = Image.new("1", (384, 400), 1)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 10, 383, 40), fill=0)          # full-width band
    d.text((5, 100), "short text", fill=0)          # narrow band -> trimmed width
    d.rectangle((0, 380, 50, 395), fill=0)          # after a long blank gap -> feed
    out, rows = decode(img)
    assert rows == img.height
    assert ImageChops.difference(out.convert("L"), img.convert("L")).getbbox() is None
    full = sum(len(c) for _, c in raster_bands(img, compress=False))
    small = sum(len(c) for _, c in raster_bands(img, compress=True))
    assert small < full / 3
    assert any(c[:2] == ESC + b"J" for _, c in raster_bands(img))
