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

from . import fixes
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
# Funny cards (pool = funny): in the pool and flagged funny_set.
MUST_INCLUDE_UN = {
    "B.F.M. (Big Furry Monster)": 15,                        # Unglued, two cards, MV 15 each
    "Gnome-Made Engine": 4,                                  # Unstable host
    "Dairy Cow": 1,                                          # Mystery Booster 2, on the very-silly list
    "Five Kids in a Trenchcoat": 3,                          # Mystery Booster playtest, very silly
    "Fruitcake Elemental": 3,                                # Happy Holidays promo, very silly
    "Noyd, Keeper of the Void": None,                        # Unknown Event, very silly (any MV)
}
# Regular cards reprinted in an Un-set: in the pool and *not* flagged funny.
NOT_FUNNY = ["Steamflogger Boss"]
MUST_EXCLUDE = [
    "Brisela, Voice of Nightmares",                          # meld result
    "Westvale Abbey // Ormendahl, Profane Prince",           # creature only on back face
    "Agadeem's Awakening // Agadeem, the Undercrypt",        # not a creature at all
    "Little Girl",                                           # MV 1/2: no X matches
    "Half-Kitten, Half-",                                    # Unstable augment, can't exist alone
    "Maular, the Next Evolution",                            # funny but only overpowered: not Un-set or very silly
    "Phyrexian Broodstar",                                   # plain playtest design, not very silly
]

# Original printing (set code, rarity) for cards whose history is well known.
FIRST_PRINTED = {
    "Grizzly Bears": ("lea", "common"),
    "Serra Angel": ("lea", "uncommon"),
    "Shivan Dragon": ("lea", "rare"),
    "Palinchron": ("ulg", "rare"),                           # oracle_cards uses an MTGO printing
    "Draco": ("pls", "rare"),
    "Dryad Arbor": ("fut", "uncommon"),
    "Delver of Secrets // Insectile Aberration": ("isd", "common"),
    "Walking Ballista": ("aer", "rare"),
    "Emrakul, the Promised End": ("emn", "mythic"),
    "Bonecrusher Giant // Stomp": ("eld", "rare"),
    "Nalathni Dragon": ("pdrc", "rare"),                     # promo 30 years before its first set
    "Sin Collector": ("dgm", "uncommon"),                    # FNM promo dated Jan 1st, same year
}

EXACT_MV = {13: {"Emrakul, the Promised End"}, 16: {"Draco"}}
EMPTY_MV = [14]
TOTAL_RANGE = (17000, 25000)

# Allowed growth per MV between snapshots: one or two set releases' worth.
def _max_growth(n: int) -> int:
    return max(10, round(n * 0.05))


def check_invariants(db: CardDB) -> List[str]:
    errors = []
    counts = db.counts()
    # MV facts about regular Magic; Un-cards (B.F.M. at 15...) don't follow them.
    serious = db.counts("serious")
    total = sum(counts.values())
    if not TOTAL_RANGE[0] <= total <= TOTAL_RANGE[1]:
        errors.append(f"total pool size {total} outside expected range {TOTAL_RANGE}")
    for mv in EMPTY_MV:
        if serious.get(mv):
            errors.append(f"MV {mv} should be empty, has {serious[mv]}")
    if any(n for mv, n in serious.items() if mv > 16):
        errors.append(f"creatures above MV 16: { {mv: n for mv, n in serious.items() if mv > 16 and n} }")
    for mv, names in EXACT_MV.items():
        got = {db.get(i)["name"] for i in db.ids_for_mv(mv, "serious")}
        if got != names:
            errors.append(f"MV {mv} should be exactly {sorted(names)}, got {sorted(got)}")
    for name, mv in MUST_INCLUDE.items():
        card = db.find(name)
        if card is None or card["name"] != name:
            errors.append(f"missing from pool: {name}")
        elif card["mv"] != mv:
            errors.append(f"{name} has MV {card['mv']}, expected {mv}")
    for name, mv in MUST_INCLUDE_UN.items():
        card = db.find(name)
        if card is None or card["name"] != name:
            errors.append(f"missing from pool: {name}")
        elif (card["mv"] if mv is not None else None, card["funny_set"]) != (mv, 1):
            errors.append(f"{name}: MV {card['mv']} funny {card['funny_set']}, expected MV {mv} funny 1")
    # Card-by-card fixes (fixes.py) still applied.
    bfm = db.con.execute("SELECT mv, faces, note FROM cards WHERE name = 'B.F.M. (Big Furry Monster)'").fetchall()
    if len(bfm) != 1 or bfm[0][0] != 15 or '"mana_cost": "{B}{B}' not in bfm[0][1] or not bfm[0][2]:
        errors.append(f"B.F.M. should be one MV 15 card with its cost and Momir note, got {len(bfm)} rows")
    curve = sorted(r[0] for r in db.con.execute("SELECT mv FROM cards WHERE name = 'Common Curve Filler'"))
    if curve and curve != list(range(1, 10)):
        errors.append(f"Common Curve Filler should be at MV 1-9, got {curve}")
    for name in fixes.EXCLUDE:
        card = db.find(name)
        if card is not None and card["name"] == name:
            errors.append(f"{name} is excluded in fixes.py but is in the pool")
    enolc = db.find("Enolc, Perfect Clone")
    if enolc is not None and (enolc["mv"], bool(enolc.get("note"))) != (0, True):
        errors.append("Enolc, Perfect Clone should be at MV 0 with its Momir note (a 0/0 dud)")
    nephilim = db.find("Awoken Nephilim")
    if nephilim is not None and (nephilim["mv"], bool(nephilim.get("note"))) != (5, True):
        errors.append("Awoken Nephilim should be at MV 5 with a Momir note")
    for name in NOT_FUNNY:
        card = db.find(name)
        if card is not None and card["funny_set"]:
            errors.append(f"{name} is a regular card but flagged funny")
    un_sets = {r[0] for r in db.con.execute("SELECT DISTINCT first_set_code FROM cards WHERE funny_set = 1")}
    missing_un = {"ugl", "unh", "ust", "unf", "unk", "cmb1"} - un_sets
    if missing_un:
        errors.append(f"no funny creatures first printed in {sorted(missing_un)}")
    for name in MUST_EXCLUDE:
        card = db.find(name)
        if card is not None and card["name"] == name:
            errors.append(f"should not be in pool: {name}")
    for name, want in FIRST_PRINTED.items():
        card = db.find(name)
        if card is not None and card["name"] == name:
            got = (card.get("first_set_code"), card.get("first_rarity"))
            if got != want:
                errors.append(f"{name} first printed {got}, expected {want}")
    no_first = [r[0] for r in db.con.execute(
        "SELECT name FROM cards WHERE first_set_code IS NULL ORDER BY name LIMIT 5")]
    if no_first:
        errors.append(f"cards with no original printing, e.g. {no_first}")
    bad_layouts = db.con.execute(
        "SELECT name, layout FROM cards WHERE layout IN ('token','double_faced_token','emblem','art_series',"
        "'vanguard','scheme','planar','augment','reversible_card','front_card') LIMIT 5").fetchall()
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
