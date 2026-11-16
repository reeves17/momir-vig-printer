"""Minimal, polite Scryfall client (stdlib only, so it also runs on a Pi).

Scryfall's API policy requires an accurate User-Agent and an Accept header on
every api.scryfall.com request, limits search/random to 2 req/s, and asks
clients to cache data for at least 24 hours. Bulk files and images live on
*.scryfall.io, which has no rate limit, but we still keep concurrency low.

Bulk files are gzipped JSONL. The /bulk-data listing exposes
`jsonl_download_uri` and `compressed_size` (the old `download_uri` / `size`
fields are gone).
"""

from __future__ import annotations

import gzip
import json
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Iterator

from . import __version__

USER_AGENT = f"MomirVigPrinter/{__version__} (personal Momir Basic printer)"
API = "https://api.scryfall.com"


def _request(url: str, accept: str = "application/json") -> urllib.request.Request:
    return urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})


def get_bytes(url: str, accept: str = "*/*", retries: int = 3, timeout: float = 60) -> bytes:
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(_request(url, accept), timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < retries:
                # Docs say 30 s; in practice a 60 s cooldown has been observed.
                time.sleep(60)
                continue
            if 500 <= e.code < 600 and attempt < retries:
                time.sleep(2 ** attempt)
                continue
            raise
        except urllib.error.URLError:
            if attempt < retries:
                time.sleep(2 ** attempt)
                continue
            raise
    raise RuntimeError("unreachable")


def get_json(url: str) -> dict:
    return json.loads(get_bytes(url, accept="application/json"))


def bulk_info(kind: str = "oracle_cards") -> dict:
    for item in get_json(f"{API}/bulk-data")["data"]:
        if item["type"] == kind:
            return item
    raise KeyError(f"no bulk file of type {kind!r}")


def download_bulk(cache_dir: Path, kind: str = "oracle_cards", force: bool = False) -> Path:
    """Download the newest bulk file unless it is already cached. Returns its path."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    info = bulk_info(kind)
    url = info["jsonl_download_uri"]
    dest = cache_dir / url.rsplit("/", 1)[-1]
    expected = info.get("compressed_size")
    if dest.exists() and not force and (expected is None or dest.stat().st_size == expected):
        return dest
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = _request(url, accept="*/*")
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as out:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            out.write(chunk)
    if expected is not None and tmp.stat().st_size != expected:
        tmp.unlink()
        raise IOError(f"truncated download of {url}")
    tmp.replace(dest)
    return dest


def latest_cached_bulk(cache_dir: Path, kind: str = "oracle_cards") -> Path | None:
    prefix = kind.replace("_", "-")
    files = sorted(cache_dir.glob(f"{prefix}-*.jsonl.gz"))
    return files[-1] if files else None


def iter_bulk(path: Path) -> Iterator[dict]:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)
