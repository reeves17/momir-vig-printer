"""Art pipeline: fetch Scryfall art crops and pre-dither them for a 384-dot printer.

Run on a PC, not the Pi: dithering ~18k images in Python takes minutes on a
desktop with several processes, and hours on a Pi Zero.

Source JPGs are kept in data/cache/art_src so art can be re-dithered with
different settings (stage 2 tuning) without downloading again. Only the 1-bit
PNGs in data/art need to go on the device.
"""

from __future__ import annotations

import io
import os
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Iterable, Optional

from PIL import Image, ImageOps

from . import scryfall

PRINT_WIDTH = 384  # dots per line on 58 mm / 203 dpi printers (48 mm printable)


@dataclass(frozen=True)
class DitherSettings:
    width: int = PRINT_WIDTH
    max_height: int = 300   # art block height cap, ~37 mm
    gamma: float = 1.25     # >1 darkens midtones; thermal heads print light
    autocontrast_cutoff: float = 1.0
    algorithm: str = "atkinson"  # "atkinson" or "floyd-steinberg"


def atkinson(gray: Image.Image) -> Image.Image:
    """Atkinson dithering (diffuses 6/8 of the error; cleaner on thermal paper)."""
    w, h = gray.size
    px = list(gray.getdata())
    out = bytearray(w * h)
    for y in range(h):
        row = y * w
        for x in range(w):
            i = row + x
            old = px[i]
            if old < 128:
                new = 0
            else:
                new = 255
                out[i] = 255
            err = (old - new) >> 3
            if err:
                if x + 1 < w:
                    px[i + 1] += err
                    if x + 2 < w:
                        px[i + 2] += err
                if y + 1 < h:
                    j = i + w
                    if x > 0:
                        px[j - 1] += err
                    px[j] += err
                    if x + 1 < w:
                        px[j + 1] += err
                    if y + 2 < h:
                        px[j + w] += err
    return Image.frombytes("L", (w, h), bytes(out)).convert("1", dither=Image.Dither.NONE)


def dither(img: Image.Image, s: DitherSettings = DitherSettings()) -> Image.Image:
    g = ImageOps.grayscale(img)
    h = round(g.height * s.width / g.width)
    g = g.resize((s.width, h), Image.LANCZOS)
    if h > s.max_height:  # centre-crop very tall art (rare for art_crop)
        top = (h - s.max_height) // 2
        g = g.crop((0, top, s.width, top + s.max_height))
    g = ImageOps.autocontrast(g, cutoff=s.autocontrast_cutoff)
    if s.gamma != 1.0:
        lut = [round(255 * ((v / 255) ** s.gamma)) for v in range(256)]
        g = g.point(lut)
    if s.algorithm == "floyd-steinberg":
        return g.convert("1")  # Pillow's default dither
    return atkinson(g)


def _dither_file(src: str, dest: str, settings: dict) -> str:
    with Image.open(src) as im:
        out = dither(im, DitherSettings(**settings))
    tmp = dest + ".tmp"
    out.save(tmp, format="PNG", optimize=True)
    os.replace(tmp, dest)
    return dest


def _download(url: str, dest: Path) -> Path:
    data = scryfall.get_bytes(url, accept="image/jpeg,*/*")
    Image.open(io.BytesIO(data)).verify()  # reject truncated/HTML responses
    tmp = dest.with_suffix(".tmp")
    tmp.write_bytes(data)
    tmp.replace(dest)
    time.sleep(0.05)  # be gentle even though scryfall.io is not rate limited
    return dest


def build_art(
    cards: Iterable[dict],
    src_dir: Path,
    art_dir: Path,
    settings: DitherSettings = DitherSettings(),
    redither: bool = False,
    download_workers: int = 4,
    dither_workers: Optional[int] = None,
    progress: Callable[[str, int, int], None] = lambda stage, done, total: None,
) -> dict:
    src_dir.mkdir(parents=True, exist_ok=True)
    art_dir.mkdir(parents=True, exist_ok=True)
    cards = [c for c in cards if c.get("art_url")]

    need_src = [c for c in cards if not (src_dir / f"{c['oracle_id']}.jpg").exists()]
    failed = []
    with ThreadPoolExecutor(max_workers=download_workers) as pool:
        futs = {pool.submit(_download, c["art_url"], src_dir / f"{c['oracle_id']}.jpg"): c for c in need_src}
        for n, f in enumerate(as_completed(futs), 1):
            try:
                f.result()
            except Exception as e:  # keep going; report at the end
                failed.append((futs[f]["name"], repr(e)))
            progress("download", n, len(need_src))

    todo = []
    for c in cards:
        src = src_dir / f"{c['oracle_id']}.jpg"
        dest = art_dir / f"{c['oracle_id']}.png"
        if src.exists() and (redither or not dest.exists()):
            todo.append((str(src), str(dest)))
    sdict = asdict(settings)
    with ProcessPoolExecutor(max_workers=dither_workers) as pool:
        futs = [pool.submit(_dither_file, s, d, sdict) for s, d in todo]
        for n, f in enumerate(as_completed(futs), 1):
            try:
                f.result()
            except Exception as e:
                failed.append(("dither", repr(e)))
            progress("dither", n, len(todo))

    return {"cards": len(cards), "downloaded": len(need_src) - len(failed), "dithered": len(todo), "failed": failed}
