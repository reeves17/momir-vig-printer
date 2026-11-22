"""Settings, read from an INI file (momir.ini in the repo, or $MOMIR_CONFIG).

Every key has a default, so the file only needs the values you change.
See deploy/momir.ini.example for the full list with comments.
"""

from __future__ import annotations

import configparser
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple

from .paths import REPO_ROOT

from .db import pool_mode


@dataclass
class Config:
    # [printer]
    port: str = "/dev/serial0"
    baud: int = 9600
    band_rows: int = 24
    feed_lines: int = 3
    max_rows_per_sec: float = 0
    heat: Optional[Tuple[int, int, int]] = None
    density: Optional[int] = None
    fixed_length: bool = True
    art: bool = True
    # [gpio]
    encoder_clk: int = 17
    encoder_dt: int = 27
    encoder_sw: int = 22
    encoder_reverse: bool = False
    tm1637_clk: int = 23
    tm1637_dio: int = 24
    # [display]
    brightness: int = 4
    digit_order: List[int] = field(default_factory=lambda: [2, 1, 0, 5, 4, 3])
    # [app]
    start_mv: int = 3
    pool: str = "both"        # both | serious | funny (funny = Un-sets, playtest, joke cards)
    lockout_s: float = 2.0
    hold_s: float = 1.5
    off_s: float = 5.0
    shutdown_command: List[str] = field(default_factory=lambda: ["sudo", "systemctl", "poweroff"])


def _ints(s: str) -> List[int]:
    return [int(x) for x in s.replace(",", " ").split()]


def load(path: Optional[Path] = None) -> Config:
    path = path or Path(os.environ.get("MOMIR_CONFIG", REPO_ROOT / "momir.ini"))
    cfg = Config()
    if not path.exists():
        return cfg
    p = configparser.ConfigParser()
    p.read(path)

    def get(section, key, conv=str):
        if p.has_option(section, key):
            setattr(cfg, key, conv(p.get(section, key)))

    b = lambda s: s.strip().lower() in ("1", "yes", "true", "on")  # noqa: E731
    get("printer", "port"); get("printer", "baud", int); get("printer", "band_rows", int)
    get("printer", "feed_lines", int); get("printer", "max_rows_per_sec", float)
    get("printer", "fixed_length", b); get("printer", "art", b)
    if p.has_option("printer", "heat") and p.get("printer", "heat").strip():
        cfg.heat = tuple(_ints(p.get("printer", "heat")))[:3]
    if p.has_option("printer", "density") and p.get("printer", "density").strip():
        cfg.density = int(p.get("printer", "density"))
    for k in ("encoder_clk", "encoder_dt", "encoder_sw", "tm1637_clk", "tm1637_dio"):
        get("gpio", k, int)
    get("gpio", "encoder_reverse", b)
    get("display", "brightness", int)
    get("display", "digit_order", _ints)
    get("app", "start_mv", int)
    if p.has_option("app", "pool"):
        cfg.pool = pool_mode(p.get("app", "pool").strip().lower())
    elif p.has_option("app", "include_funny"):   # older configs
        cfg.pool = pool_mode(b(p.get("app", "include_funny")))
    get("app", "lockout_s", float); get("app", "hold_s", float); get("app", "off_s", float)
    get("app", "shutdown_command", str.split)
    return cfg
