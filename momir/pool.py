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
  `legalities.vintage == "not_legal"` removes Alchemy/digital-only and
  silver-border/acorn cards while keeping banned ones (ante) and the
  black-border Unfinity cards.
* Scryfall's `cmc` already counts X as 0 and uses the creature half for
  adventure/prepare cards, so it is used directly as MV.
"""

from __future__ import annotations

from typing import Optional

# Layouts that are never creature *cards* in a Magic deck.
EXTRA_LAYOUTS = frozenset({
    "token", "double_faced_token", "emblem", "art_series", "vanguard", "scheme",
    "planar", "augment", "host", "reversible_card", "front_card",
})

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


def exclusion_reason(card: dict) -> Optional[str]:
    """None if the card is in the Momir pool, else a short reason code."""
    layout = card.get("layout")
    if layout in EXTRA_LAYOUTS:
        return f"layout:{layout}"
    if card.get("type_line", "").startswith("Token"):
        return "token"
    if "Creature" not in (front_face(card).get("type_line") or ""):
        if "Creature" in (card.get("type_line") or ""):
            return "back-face-only creature"
        return "not a creature"
    if card.get("legalities", {}).get("vintage") == "not_legal":
        return "not paper-legal (digital/Alchemy/silver-border/preview)"
    if is_meld_result(card):
        return "meld result"
    return None


def _face_record(face: dict) -> dict:
    return {k: face[k] for k in FACE_FIELDS if face.get(k) not in (None, "")}


def _art_url(card: dict) -> Optional[str]:
    uris = card.get("image_uris")
    if not uris and card.get("card_faces"):
        uris = card["card_faces"][0].get("image_uris")
    return (uris or {}).get("art_crop")


def to_record(card: dict) -> dict:
    """Reduce a Scryfall card object to what the device needs to print it."""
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
    first = faces_src[0] if faces_src else card
    return {
        "oracle_id": card["oracle_id"],
        "name": card["name"],
        "mv": int(card.get("cmc") or 0),
        "layout": layout,
        "faces": faces,
        "art_url": _art_url(card),
        "artist": card.get("artist") or first.get("artist"),
        "set_code": card.get("set"),
        "set_type": card.get("set_type"),
        "scryfall_uri": card.get("scryfall_uri"),
        "funny_set": 1 if card.get("set_type") == "funny" else 0,
        "vintage_banned": 1 if card.get("legalities", {}).get("vintage") == "banned" else 0,
    }
