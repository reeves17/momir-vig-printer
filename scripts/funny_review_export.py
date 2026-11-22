"""Export every funny card for a slip review (see docs/funny-review.md).

    .venv/bin/python scripts/funny_review_export.py [OUT_DIR] [CHUNKS]

Writes OUT_DIR/chunk1..N.jsonl (one card per line: what the slip prints, the full
Scryfall data, the path of its rendered slip) and OUT_DIR/slips/NNN.png.
Defaults: data/funny-review, 4 chunks.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from momir import art, paths, render, scryfall  # noqa: E402
from momir.db import CardDB  # noqa: E402

# Text that defines '*' or '?' stats itself (dice, "equal to", modes, "as it enters").
DEFINES_STATS = re.compile(r"(power|toughness)[^.]{0,80}(equal|is the|are each|is twice|is half|number of|becomes)"
                           r"|enters with|as a copy|copy of|is \d+/\d+|\(\d+/\d+\)|base power and toughness \d"
                           r"|size\s*→", re.I)


def undefined(card: dict) -> list:
    """Why a funny card's cost or stats are undefined in Momir, if they are and no fix covers it."""
    f = card["faces"][0]
    text = f.get("oracle_text", "")
    stats = f.get("power", "") + f.get("toughness", "")
    why = []
    if ("*" in stats or "?" in stats) and not DEFINES_STATS.search(text):
        why.append("*/? stats not defined by its text")
    if not f.get("mana_cost") and card["mv"] > 0:
        why.append("no mana cost but MV > 0")
    if re.search(r"\bcommander", text, re.I) and ("*" in stats or not f.get("mana_cost")):
        why.append("cost or stats come from a commander")
    return [] if card.get("note") else why


FIELDS = ("layout", "mana_cost", "cmc", "type_line", "oracle_text", "power", "toughness", "loyalty",
          "flavor_text", "keywords", "frame_effects", "security_stamp", "attraction_lights",
          "border_color", "watermark", "promo_types")


def main(out: Path, chunks: int) -> None:
    (out / "slips").mkdir(parents=True, exist_ok=True)
    db = CardDB(paths.DB_PATH)
    cards = sorted((r for r in db.all() if r["funny_set"]), key=lambda r: (r["name"], r["mv"], r["oracle_id"]))
    wanted = {r["oracle_id"].split("#")[0] for r in cards}
    raw = {}
    for c in scryfall.iter_bulk(scryfall.latest_cached_bulk(paths.CACHE_DIR, "oracle_cards")):
        if c.get("oracle_id") in wanted:
            d = {k: c.get(k) for k in FIELDS if c.get(k) not in (None, [], "")}
            if c.get("all_parts"):
                d["all_parts"] = [{k: p.get(k) for k in ("component", "name", "type_line")} for p in c["all_parts"]]
            if c.get("card_faces"):
                d["card_faces"] = [{k: f.get(k) for k in ("name", "mana_cost", "type_line", "oracle_text",
                                                          "power", "toughness") if f.get(k)} for f in c["card_faces"]]
            raw[c["oracle_id"]] = d
    entries = []
    for i, r in enumerate(cards):
        img = render.render_card(r, render.load_art(art.art_key(r)), len(db.ids_for_mv(r["mv"], "funny")))
        img.save(out / "slips" / f"{i:03d}.png")
        entries.append({
            "n": i, "name": r["name"], "oracle_id": r["oracle_id"], "mv": r["mv"],
            "first_printed": f'{r["first_set_name"]} ({r["first_set_code"]}) {r["first_year"]}',
            "slip_prints": {"faces": r["faces"], "note": r.get("note"),
                            "art": bool(r.get("artist")) and render.load_art(art.art_key(r)) is not None},
            "scryfall": raw.get(r["oracle_id"].split("#")[0], {}),
            "slip_image": f"slips/{i:03d}.png",
        })
    size = -(-len(entries) // chunks)
    for k in range(chunks):
        part = entries[k * size:(k + 1) * size]
        (out / f"chunk{k + 1}.jsonl").write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in part))
        print(f"chunk{k + 1}.jsonl: {len(part)} cards")
    print(f"{len(entries)} funny cards -> {out}")
    # Cards whose cost or stats don't exist in Momir are never just weak duds: each needs a fix
    # in momir/fixes.py. (Enolc, Perfect Clone was missed in the first triage for this reason.)
    flagged = [(c["name"], why) for c in cards if (why := undefined(c))]
    print(f"\nundefined cost or stats with no fix: {len(flagged)}")
    for name, why in flagged:
        print(f"  {name}: {'; '.join(why)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else paths.DATA_DIR / "funny-review",
         int(sys.argv[2]) if len(sys.argv) > 2 else 4)
