"""Hand fixes for funny cards whose Scryfall data doesn't make a sensible Momir slip.

Found on 2026-11-22 by reviewing every funny card's slip (docs/troubleshooting.md,
"Funny cards that printed wrong or made no sense"). General problems are fixed for
all cards in pool.py and render.py: flavor text and watermarks the rules refer to,
playtest art frames, "(1/4)" stats inside parentheses. This module only holds the
card-by-card fixes:

* B.F.M. (Big Furry Monster) is one creature printed across two cards. Scryfall has
  each half as its own card, and each half's text stops mid-sentence. They become
  one slip: full text, 15 black mana, 99/99, both halves of the painting, and a
  note that the "cast both" and "sacrifice the other" sentences don't apply.
* Common Curve Filler has its number chosen during deckbuilding. It becomes one
  card at each MV 1-9 with that number as its cost, power and toughness.
* Awoken Nephilim copies a Guildpact Nephilim chosen during deckbuilding; every
  one of those is MV 5, so it moves from MV 0 to MV 5.
* Cards that make a choice before the game get a "Momir:" note saying to make it
  when the token is created.
* Enolc, Perfect Clone copies a partner commander, which Momir doesn't have, so
  its note says it's a 0/0 that dies: a dud, like Walking Ballista at X = 0.

Regular Momir already has dud rolls (0/0 X creatures, "when you cast" triggers,
commander-only text), so cards that are merely weak as tokens are left alone.
"""

from __future__ import annotations

import copy
from typing import List

BFM = "B.F.M. (Big Furry Monster)"
BFM_FACE = {
    "name": BFM,
    "mana_cost": "{B}" * 15,
    "type_line": "Creature — The Biggest, Baddest, Nastiest, Scariest Creature You'll Ever See",
    "oracle_text": "You must cast both B.F.M. cards to put B.F.M. onto the battlefield. If one B.F.M. "
                   "card leaves the battlefield, sacrifice the other.\n"
                   "B.F.M. can't be blocked except by three or more creatures.",
    "power": "99",
    "toughness": "99",
}

CURVE_FILLER = "Common Curve Filler"

NOTES = {
    # The merged slip keeps both halves' text; two sentences of it are about the real cards.
    BFM: "this token is the whole B.F.M. It isn't cast, and there's no other card to sacrifice.",
    "Inspirational Antelope": "choose the keyword or ability word when this token is created.",
    "Built Bear": "spend its 1 free point when this token is created.",
    "Your Favorite Missing Character": "make its deckbuilding choices when this token is created.",
    "The Strixhaven-Lorwyn Rover": "choose the college and creature type when this token is created.",
    "Convention Maro": "choose an [A] and a [B] when this token is created.",
    "The Faction Dragon": "it isn't your commander, so it has no faction and no mana cost.",
    "Awoken Nephilim": "name a Nephilim from Guildpact when this token is created. "
                       "It's a copy of that card, and legendary.",
    # Its cost and */* come from a partner commander, which Momir doesn't have, so
    # it's a 0/0. Making it a Clone was tried and rejected: at MV 0 (no mana, just a
    # discard) a free copy of your best creature is far stronger than anything else there.
    "Enolc, Perfect Clone": "there are no commanders, so it copies nothing. It's a 0/0 and dies.",
}
MV = {"Awoken Nephilim": 5}


def merge_bfm(records: List[dict]) -> List[dict]:
    halves = [r for r in records if r["name"] == BFM]
    if len(halves) != 2:
        return records
    left, right = sorted(halves, key=lambda r: bool(r["faces"][0].get("mana_cost")))
    whole = dict(right, faces=[dict(BFM_FACE)], mv=15)
    urls = [u for u in (left.get("art_url"), right.get("art_url")) if u]
    whole["art_url"] = " ".join(urls) or None
    return [whole if r is right else r for r in records if r is not left]


def expand_curve_filler(records: List[dict]) -> List[dict]:
    out = []
    for r in records:
        if r["name"] != CURVE_FILLER:
            out.append(r)
            continue
        for n in range(1, 10):
            v = copy.deepcopy(r)
            v.update(oracle_id=f"{r['oracle_id']}#{n}", art_id=r["oracle_id"], mv=n,
                     note=f"the number chosen is {n}.")
            v["faces"][0].update(mana_cost=f"{{{n}}}", power=str(n), toughness=str(n))
            out.append(v)
    return out


def apply(records: List[dict]) -> List[dict]:
    """Card-by-card fixes, after pool.to_record. Returns a new list."""
    records = merge_bfm(records)
    records = expand_curve_filler(records)
    out = []
    for r in records:
        if r["name"] in NOTES or r["name"] in MV:
            r = dict(r, note=NOTES.get(r["name"], r.get("note")), mv=MV.get(r["name"], r["mv"]))
        out.append(r)
    return out
