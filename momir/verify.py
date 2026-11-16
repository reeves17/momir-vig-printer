"""Quality checks for a built card index.

Two kinds of check run after every `momir build-data`:

1. Invariants that must always hold (MV 14 is empty, MV 13 is only Emrakul,
   meld results and back-face-only creatures are out, the `games` trap did not
   drop Palinchron...).
2. A per-MV count snapshot. New sets only *add* creatures, so a count that
   drops, or jumps by more than a new set could explain, means the filter
   changed or broke. Review the diff and accept it with --update-snapshot.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

from .db import CardDB

MUST_INCLUDE = {
    "Palinchron": 7,                                        # `games` trap: represented by an MTGO-only printing
    "Delver of Secrets // Insectile Aberration": 1,         # transform DFC
    "Bonecrusher Giant // Stomp": 3,                         # adventure: creature half's MV
    "Akki Lavarunner // Tok-Tok, Volcano Born": 4,           # flip card
    "Walking Ballista": 0,                                   # X counts as 0
    "Dryad Arbor": 0,                                        # no mana cost
    "Draco": 16,
    "Emrakul, the Promised End": 13,
    "Hanweir Garrison": 3,                                   # meld *part* stays
}
MUST_EXCLUDE = [
    "Brisela, Voice of Nightmares",                          # meld result
    "Westvale Abbey // Ormendahl, Profane Prince",           # creature only on back face
    "Agadeem's Awakening // Agadeem, the Undercrypt",        # not a creature at all
]

EXACT_MV = {13: {"Emrakul, the Promised End"}, 16: {"Draco"}}
EMPTY_MV = [14]
TOTAL_RANGE = (17000, 25000)

# Allowed growth per MV between snapshots: one or two set releases' worth.
def _max_growth(n: int) -> int:
    return max(10, round(n * 0.05))


def check_invariants(db: CardDB) -> List[str]:
    errors = []
    counts = db.counts()
    total = sum(counts.values())
    if not TOTAL_RANGE[0] <= total <= TOTAL_RANGE[1]:
        errors.append(f"total pool size {total} outside expected range {TOTAL_RANGE}")
    for mv in EMPTY_MV:
        if counts.get(mv):
            errors.append(f"MV {mv} should be empty, has {counts[mv]}")
    if any(n for mv, n in counts.items() if mv > 16):
        errors.append(f"creatures above MV 16: { {mv: n for mv, n in counts.items() if mv > 16 and n} }")
    for mv, names in EXACT_MV.items():
        got = {db.get(i)["name"] for i in db.ids_for_mv(mv)}
        if got != names:
            errors.append(f"MV {mv} should be exactly {sorted(names)}, got {sorted(got)}")
    for name, mv in MUST_INCLUDE.items():
        card = db.find(name)
        if card is None or card["name"] != name:
            errors.append(f"missing from pool: {name}")
        elif card["mv"] != mv:
            errors.append(f"{name} has MV {card['mv']}, expected {mv}")
    for name in MUST_EXCLUDE:
        card = db.find(name)
        if card is not None and card["name"] == name:
            errors.append(f"should not be in pool: {name}")
    bad_layouts = db.con.execute(
        "SELECT name, layout FROM cards WHERE layout IN ('token','double_faced_token','emblem','art_series',"
        "'vanguard','scheme','planar','augment','host','reversible_card','front_card') LIMIT 5").fetchall()
    if bad_layouts:
        errors.append(f"non-card layouts leaked into pool: {[tuple(r) for r in bad_layouts]}")
    return errors


def load_snapshot(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def compare_snapshot(db: CardDB, snapshot: dict) -> List[str]:
    if not snapshot:
        return ["no snapshot yet; run `momir verify --update-snapshot` to record one"]
    errors = []
    counts = db.counts()
    snap = {int(k): v for k, v in snapshot["counts"].items()}
    for mv in sorted(set(counts) | set(snap)):
        now, before = counts.get(mv, 0), snap.get(mv, 0)
        if now < before:
            errors.append(f"MV {mv}: {before} -> {now} (pool shrank; filter regression?)")
        elif now - before > _max_growth(before):
            errors.append(f"MV {mv}: {before} -> {now} (grew by more than {_max_growth(before)})")
    return errors


def write_snapshot(db: CardDB, path: Path) -> dict:
    meta = db.meta()
    counts = db.counts()
    snap = {
        "source": meta.get("source"),
        "bulk_updated_at": meta.get("bulk_updated_at"),
        "total": sum(counts.values()),
        "counts": {str(k): v for k, v in counts.items()},
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(snap, indent=2) + "\n")
    return snap
