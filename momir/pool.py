"""Which Scryfall oracle objects belong in the Momir pool, and what to print for them.

Rules (see reports/Momir Vig printer build guide.md):

* Momir makes a token copy of a random *creature card* with mana value X.
  Off the battlefield a card has its front face's characteristics (split cards
  combine both halves), so the creature test uses the front face.
* `t:creature`-style matching on the combined type line wrongly pulls in
  back-face-only creatures (Westvale Abbey, Invasion battles). We check face 0.
* Meld results (Brisela...) are listed as their own oracle objects with an MV;
  they are never cards in a library, so they are excluded.
* In oracle_cards, `games` describes only the one printing chosen to represent
  the card, so filtering on it drops ~1,000 real paper creatures. Instead,
  `legalities.vintage == "not_legal"` removes Alchemy/digital-only cards,
  playtest cards and other joke-set extras, while keeping banned ones (ante).
* Funny cards are in too, flagged `funny_set` so the device can leave them
  out or play with only them. A creature that isn't Vintage-legal but has a
  released paper printing is a candidate. fixes.funny_filter then keeps every
  Un-set card (Unglued, Unhinged, Unstable, Unsanctioned, Unfinity, with their
  silver-border, acorn and host cards), plus only the "very silly" cards from
  other joke sets (fixes.silly_keep). Black-border cards first printed in a funny set (Unfinity) are
  flagged too; regular cards a joke set reprinted (Steamflogger Boss) are not.
  Still out: digital-only cards, previews of unreleased sets, augments (which
  can't exist on their own), and Little Girl, whose mana value of 1/2 no X can
  match.
* Scryfall's `cmc` already counts X as 0 and uses the creature half for
  adventure/prepare cards, so it is used directly as MV.

The slip also names the card's *original* printing. oracle_cards represents
each card by one printing Scryfall picks (often a recent reprint), so the
original comes from the `default_cards` bulk file, which lists every printing:
the earliest paper printing wins, except that a promo from less than a year
before the card's first real set (prerelease, launch, Game Day, convention and
league promos) counts as a preview of that set, so the set wins. Promo series
dated January 1st (yearly ones like FNM) count that year from December 31st.
A card that debuted as a promo long before any set (Nalathni Dragon, Dragon
Con 1994) keeps the promo, and cards with no paper printing at all fall back
to their earliest digital one.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Iterable, Optional

# Layouts that are never creature *cards* in a Magic deck.
EXTRA_LAYOUTS = frozenset({
    "token", "double_faced_token", "emblem", "art_series", "vanguard", "scheme",
    "planar", "augment", "reversible_card", "front_card",
})

# The Un-sets, for checks and docs; the funny pool is wider (see the module docstring).
UN_SETS = frozenset({"ugl", "unh", "ust", "und", "unf"})

# Layouts whose card_faces[0] is the face the card has off the battlefield.
FRONT_FACE_LAYOUTS = frozenset({"transform", "modal_dfc", "flip", "meld", "adventure", "prepare"})

# Faces printed after the front face, with the label shown on the slip.
# A token copy of a transforming DFC can transform (CR 707.8a); flip cards flip.
# MDFC tokens can't turn over and adventure/prepare halves are irrelevant on
# the battlefield, so only the front face is printed for those.
SECONDARY_FACE_LABEL = {"transform": "TRANSFORMS INTO", "flip": "FLIPS INTO"}

FACE_FIELDS = ("name", "mana_cost", "type_line", "oracle_text", "power", "toughness", "loyalty", "defense")


def front_face(card: dict) -> dict:
    faces = card.get("card_faces")
    if faces and card.get("layout") in FRONT_FACE_LAYOUTS:
        return faces[0]
    return card


def is_meld_result(card: dict) -> bool:
    return any(
        p.get("component") == "meld_result" and p.get("name") == card.get("name")
        for p in card.get("all_parts") or ()
    )


def un_set_ids(printings: Iterable[dict]) -> set:
    """Oracle IDs of every card with a printing in an Un-set."""
    return {c["oracle_id"] for c in printings if c.get("set") in UN_SETS and c.get("oracle_id")}


def released_paper_ids(printings: Iterable[dict], today: Optional[date] = None) -> set:
    """Oracle IDs of every card with a paper printing released on or before `today`."""
    cutoff = (today or date.today()).isoformat()
    return {c["oracle_id"] for c in printings
            if c.get("oracle_id") and not c.get("digital") and (c.get("released_at") or "9999") <= cutoff}


def exclusion_reason(card: dict, paper_ids: Optional[set] = None) -> Optional[str]:
    """None if the card is in the Momir pool, else a short reason code.

    `paper_ids` (released_paper_ids) lets cards that aren't Vintage-legal in as
    funny cards when they have a released paper printing. Without it, every
    card that isn't Vintage-legal is out.
    """
    layout = card.get("layout")
    if layout in EXTRA_LAYOUTS:
        return f"layout:{layout}"
    if card.get("type_line", "").startswith("Token"):
        return "token"
    if "Creature" not in (front_face(card).get("type_line") or ""):
        if "Creature" in (card.get("type_line") or ""):
            return "back-face-only creature"
        return "not a creature"
    if card.get("legalities", {}).get("vintage") == "not_legal" and card.get("oracle_id") not in (paper_ids or ()):
        return "not legal and not in paper yet (digital-only, Alchemy, preview)"
    cmc = card.get("cmc") or 0
    if cmc != int(cmc):
        return "fractional mana value (no X matches)"
    if is_meld_result(card):
        return "meld result"
    return None


def _face_record(face: dict) -> dict:
    return {k: face[k] for k in FACE_FIELDS if face.get(k) not in (None, "")}


# Playtest cards' "art crop" is the whole playtest card: a cut-off name band, the
# drawing in its box, then the card's own type bar. Keep just the drawing.
PLAYTEST_ART_TRIM = "0.09,0.075,0.91,0.815"

WATERMARK_NAMES = {
    "agentsofsneak": "Agents of S.N.E.A.K.", "crossbreedlabs": "Crossbreed Labs",
    "goblinexplosioneers": "Goblin Explosioneers", "leagueofdastardlydoom": "League of Dastardly Doom",
    "orderofthewidget": "Order of the Widget",
}


def card_details(card: dict) -> Optional[str]:
    """Printed attributes the rules text refers to but a slip wouldn't otherwise show."""
    text = " ".join([card.get("oracle_text") or ""] +
                    [f.get("oracle_text") or "" for f in card.get("card_faces") or []]).lower()
    parts = []
    if "watermark" in text and card.get("watermark"):
        wm = card["watermark"]
        parts.append(f"Watermark: {WATERMARK_NAMES.get(wm, wm.title())}")
    if "collector number" in text and card.get("collector_number"):
        parts.append(f"Collector number: {card['collector_number']}")
    if "border" in text and card.get("border_color"):
        parts.append(f"Border: {card['border_color']}")
    return " · ".join(parts) or None


def _flavor(card: dict) -> Optional[str]:
    """The flavor text, only for cards whose rules refer to it (say it aloud, count it...)."""
    text = " ".join([card.get("oracle_text") or ""] +
                    [f.get("oracle_text") or "" for f in card.get("card_faces") or []])
    if "flavor text" not in text.lower():
        return None
    flavor = card.get("flavor_text") or next(
        (f.get("flavor_text") for f in card.get("card_faces") or [] if f.get("flavor_text")), None)
    return flavor


def _art_url(card: dict) -> Optional[str]:
    uris = card.get("image_uris")
    if not uris and card.get("card_faces"):
        uris = card["card_faces"][0].get("image_uris")
    return (uris or {}).get("art_crop")


# Set types that hold promos and extras rather than a card's real first appearance.
SIDE_SET_TYPES = frozenset({
    "promo", "token", "memorabilia", "minigame", "treasure_chest", "vanguard", "alchemy",
})

RARITY_LABEL = {
    "common": "Common", "uncommon": "Uncommon", "rare": "Rare",
    "mythic": "Mythic Rare", "special": "Special", "bonus": "Bonus",
}

NO_PRINTING = {"first_set_code": None, "first_set_name": None, "first_year": None, "first_rarity": None}


# A promo dated this close before a card's first real-set printing is treated
# as a preview of that set. Scryfall dates some promo series by one date for the
# whole series (Game Day 2022 is all April), so this is generous on purpose.
PROMO_LEAD_DAYS = 365


def printing_rank(card: dict) -> Optional[tuple]:
    """Sort key among a card's printings (lowest = earliest); None if it can't be the original."""
    if card.get("oversized") or not card.get("oracle_id") or not card.get("released_at"):
        return None
    # Paper beats digital: Scryfall flags a few paper-legal cards as digital only
    # (e.g. "Name Sticker" Goblin), and those fall back to their digital printing.
    return (bool(card.get("digital")), card["released_at"], card.get("set") or "", card.get("collector_number") or "")


def is_promo_printing(card: dict) -> bool:
    return card.get("set_type") in SIDE_SET_TYPES or bool(card.get("promo"))


def printing_fields(card: dict) -> dict:
    return {
        "first_set_code": card.get("set"),
        "first_set_name": card.get("set_name"),
        "first_year": int(card["released_at"][:4]),
        "first_rarity": card.get("rarity"),
        "first_set_type": card.get("set_type"),   # for the funny flag; not stored
    }


def _promo_window_end(promo: dict) -> date:
    """Latest real-set release date that still counts as this promo's set."""
    d = date.fromisoformat(promo["released_at"])
    if (d.month, d.day) == (1, 1):
        # Yearly promo series (Arena League, FNM, Duels promos) are all dated
        # January 1st, so only the year is known.
        d = date(d.year, 12, 31)
    return d + timedelta(days=PROMO_LEAD_DAYS)


def original_printings(printings: Iterable[dict]) -> dict:
    """oracle_id -> printing_fields of its original printing, from every printing of every card."""
    earliest: dict = {}       # oracle_id -> (rank, card), any printing
    earliest_set: dict = {}   # oracle_id -> (rank, card), real-set printings only
    for card in printings:
        rank = printing_rank(card)
        if rank is None:
            continue
        oid = card["oracle_id"]
        if oid not in earliest or rank < earliest[oid][0]:
            earliest[oid] = (rank, card)
        if not is_promo_printing(card) and (oid not in earliest_set or rank < earliest_set[oid][0]):
            earliest_set[oid] = (rank, card)
    out = {}
    for oid, (rank, card) in earliest.items():
        in_set = earliest_set.get(oid)
        if (is_promo_printing(card) and in_set and in_set[0][0] == rank[0]
                and date.fromisoformat(in_set[1]["released_at"]) <= _promo_window_end(card)):
            card = in_set[1]
        out[oid] = printing_fields(card)
    return out


def first_printed_text(card: dict) -> Optional[str]:
    """'Urza's Destiny (UDS) 1999 · Rare', or None if unknown."""
    if not card.get("first_set_name"):
        return None
    text = f"{card['first_set_name']} ({(card.get('first_set_code') or '').upper()})"
    if card.get("first_year"):
        text += f" {card['first_year']}"
    rarity = card.get("first_rarity")
    if rarity:
        text += f" · {RARITY_LABEL.get(rarity, rarity.title())}"
    return text


def to_record(card: dict, first: Optional[dict] = None) -> dict:
    """Reduce a Scryfall card object to what the device needs to print it.

    `first` is the card's original printing from original_printings(); without
    one, the oracle object's own printing is used.
    """
    if first is None:
        first = printing_fields(card) if printing_rank(card) is not None else NO_PRINTING
    layout = card.get("layout", "normal")
    faces_src = card.get("card_faces") or []
    if layout in FRONT_FACE_LAYOUTS and faces_src:
        faces = [_face_record(faces_src[0])]
        label = SECONDARY_FACE_LABEL.get(layout)
        if label and len(faces_src) > 1:
            back = _face_record(faces_src[1])
            back["label"] = label
            faces.append(back)
    elif layout == "split" and faces_src:
        faces = [_face_record(f) for f in faces_src]
    else:
        faces = [_face_record(card)]
    # Root-level P/T for adventure cards etc. lives on the card, not the face.
    for k in ("power", "toughness", "loyalty", "defense"):
        if k not in faces[0] and card.get(k) not in (None, "") and layout != "split":
            faces[0][k] = card[k]
    face0 = faces_src[0] if faces_src else card
    flavor, details = _flavor(card), card_details(card)
    if flavor:
        faces[0]["flavor"] = flavor
    if details:
        faces[0]["details"] = details
    return {
        "oracle_id": card["oracle_id"],
        "name": card["name"],
        "mv": int(card.get("cmc") or 0),
        "layout": layout,
        "faces": faces,
        "art_url": _art_url(card),
        "artist": card.get("artist") or face0.get("artist"),
        "set_code": card.get("set"),
        "set_type": card.get("set_type"),
        "scryfall_uri": card.get("scryfall_uri"),
        # Funny: not tournament-legal, or born in a funny set (black-border Unfinity).
        # Not a regular card a joke set reprinted (Steamflogger Boss in Unstable).
        "funny_set": 1 if (card.get("legalities", {}).get("vintage") == "not_legal"
                           or first.get("first_set_type") == "funny") else 0,
        "vintage_banned": 1 if card.get("legalities", {}).get("vintage") == "banned" else 0,
        **{k: first.get(k) for k in NO_PRINTING},
        "art_id": None,
        "art_trim": PLAYTEST_ART_TRIM if "playtest" in (card.get("promo_types") or []) else None,
        "note": None,
    }
