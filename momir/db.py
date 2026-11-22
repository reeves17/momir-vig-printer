"""SQLite card index: one row per Momir-eligible oracle ID."""

from __future__ import annotations

import json
import secrets
import sqlite3
from pathlib import Path
from typing import Iterable, Optional

SCHEMA_VERSION = 3
MAX_MV = 16  # Draco. Nothing above it exists, but the device still accepts higher X.

# Which cards a roll draws from: everything, no funny cards, or only funny cards
# (Un-sets, playtest cards, joke promos; see pool.py).
POOL_MODES = ("both", "serious", "funny")
_POOL_WHERE = {"both": "", "serious": " AND funny_set = 0", "funny": " AND funny_set = 1"}


def pool_mode(pool) -> str:
    """Normalise a pool: a POOL_MODES name, or the old include_funny bool."""
    if pool is True:
        return "both"
    if pool is False:
        return "serious"
    if pool in POOL_MODES:
        return pool
    raise ValueError(f"pool must be one of {POOL_MODES}, not {pool!r}")

SCHEMA = """
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE cards (
    oracle_id      TEXT PRIMARY KEY,
    name           TEXT NOT NULL,
    mv             INTEGER NOT NULL,
    layout         TEXT NOT NULL,
    faces          TEXT NOT NULL,      -- JSON list of faces to print
    art_url        TEXT,
    artist         TEXT,
    set_code       TEXT,
    set_type       TEXT,
    scryfall_uri   TEXT,
    funny_set      INTEGER NOT NULL,   -- black-border Unfinity-style cards
    vintage_banned INTEGER NOT NULL,   -- ante cards etc.
    first_set_code TEXT,               -- original printing (see pool.original_printings)
    first_set_name TEXT,
    first_year     INTEGER,
    first_rarity   TEXT,
    art_id         TEXT,               -- art file name if not oracle_id (card variants share art)
    art_trim       TEXT,               -- "l,t,r,b" fractions of the art crop to keep (playtest frames)
    note           TEXT                -- "Momir:" note printed on the slip (see fixes.py)
);
CREATE INDEX cards_mv ON cards (mv);
CREATE INDEX cards_name ON cards (name COLLATE NOCASE);
"""

COLUMNS = ("oracle_id", "name", "mv", "layout", "faces", "art_url", "artist",
           "set_code", "set_type", "scryfall_uri", "funny_set", "vintage_banned",
           "first_set_code", "first_set_name", "first_year", "first_rarity",
           "art_id", "art_trim", "note")


def write_db(path: Path, records: Iterable[dict], meta: dict) -> None:
    """Write a fresh database atomically (build to a temp file, then rename)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".db.tmp")
    if tmp.exists():
        tmp.unlink()
    con = sqlite3.connect(tmp)
    try:
        con.executescript(SCHEMA)
        rows = []
        for r in records:
            r = dict(r, faces=json.dumps(r["faces"], ensure_ascii=False))
            rows.append(tuple(r.get(c) for c in COLUMNS))
        con.executemany(f"INSERT INTO cards VALUES ({','.join('?' * len(COLUMNS))})", rows)
        meta = dict(meta, schema_version=SCHEMA_VERSION)
        con.executemany("INSERT INTO meta VALUES (?, ?)",
                        [(k, v if isinstance(v, str) else json.dumps(v)) for k, v in meta.items()])
        con.commit()
    finally:
        con.close()
    tmp.replace(path)


class CardDB:
    def __init__(self, path: Path):
        if not path.exists():
            raise FileNotFoundError(f"{path} not found; run `momir build-data` first")
        self.con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        self.con.row_factory = sqlite3.Row

    def close(self) -> None:
        self.con.close()

    def meta(self) -> dict:
        return {r["key"]: r["value"] for r in self.con.execute("SELECT key, value FROM meta")}

    @staticmethod
    def _where(pool) -> str:
        return _POOL_WHERE[pool_mode(pool)]

    def counts(self, pool="both") -> dict:
        q = f"SELECT mv, COUNT(*) AS n FROM cards WHERE 1=1{self._where(pool)} GROUP BY mv"
        found = {r["mv"]: r["n"] for r in self.con.execute(q)}
        top = max([MAX_MV, *found])
        return {mv: found.get(mv, 0) for mv in range(0, top + 1)}

    def ids_for_mv(self, mv: int, pool="both") -> list:
        q = f"SELECT oracle_id FROM cards WHERE mv = ?{self._where(pool)} ORDER BY oracle_id"
        return [r[0] for r in self.con.execute(q, (mv,))]

    def get(self, oracle_id: str) -> Optional[dict]:
        row = self.con.execute("SELECT * FROM cards WHERE oracle_id = ?", (oracle_id,)).fetchone()
        return _row(row)

    def find(self, name: str) -> Optional[dict]:
        """Exact (case-insensitive) name match, else a front-face match, else a prefix match."""
        for q, arg in (
            ("SELECT * FROM cards WHERE name = ? COLLATE NOCASE", name),
            ("SELECT * FROM cards WHERE name LIKE ? COLLATE NOCASE", name + " // %"),
            ("SELECT * FROM cards WHERE name LIKE ? COLLATE NOCASE ORDER BY length(name)", name + "%"),
        ):
            row = self.con.execute(q, (arg,)).fetchone()
            if row:
                return _row(row)
        return None

    def all(self) -> list:
        return [_row(r) for r in self.con.execute("SELECT * FROM cards ORDER BY mv, name")]

    def roll(self, mv: int, rng=None, pool="both") -> Optional[dict]:
        """Uniform pick over oracle IDs with mana value `mv`; None if the pool is empty."""
        ids = self.ids_for_mv(mv, pool)
        if not ids:
            return None
        rng = rng or secrets.SystemRandom()
        return self.get(rng.choice(ids))


def _row(row) -> Optional[dict]:
    if row is None:
        return None
    d = dict(row)
    d["faces"] = json.loads(d["faces"])
    return d
