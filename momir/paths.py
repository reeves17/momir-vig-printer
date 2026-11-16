"""Filesystem locations. Override the data root with MOMIR_DATA_DIR."""

from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("MOMIR_DATA_DIR", REPO_ROOT / "data"))

CACHE_DIR = DATA_DIR / "cache"          # bulk files + source art JPGs (PC only)
ART_SRC_DIR = CACHE_DIR / "art_src"
ART_DIR = DATA_DIR / "art"              # pre-dithered 1-bit PNGs (ship to device)
DB_PATH = DATA_DIR / "momir.db"         # card index (ship to device)
SAMPLES_DIR = DATA_DIR / "samples"

SNAPSHOT_PATH = REPO_ROOT / "snapshots" / "mv_counts.json"
FONTS_DIR = REPO_ROOT / "fonts"         # optional: drop regular.ttf / bold.ttf here
