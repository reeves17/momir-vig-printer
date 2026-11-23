"""Pipeline for rating every creature at some mana values as a Momir token (bad / decent / good).

See docs/research/mv-ratings.md for the method; the rating itself is done by Claude Sonnet
subagents reading the files this script writes. Steps, each run from the repo root:

    .venv/bin/python scripts/mv_ratings.py export   DIR --mv 7 8 9   # pass 1 batches (+ calibration)
    # ... pass 1 agents write DIR/ratings{k}.json ...
    .venv/bin/python scripts/mv_ratings.py pass2    DIR              # pass 2 batches, shuffled
    # ... pass 2 agents write DIR/pass2/ratings{k}.json ...
    .venv/bin/python scripts/mv_ratings.py tiebreak DIR              # disagreements + land-type cases
    # ... tie-break agents write DIR/tiebreak{k}_out.json ...
    .venv/bin/python scripts/mv_ratings.py holistic DIR              # small bodies, vs a vanilla N/N
    # ... holistic agents write DIR/holistic{k}_out.json ...
    .venv/bin/python scripts/mv_ratings.py final    DIR              # merge and tally

Agent instructions are the rubric files in docs/research/ plus the prompts recorded there.
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from momir.db import CardDB  # noqa: E402
from momir.paths import DB_PATH  # noqa: E402

CALIBRATION = ["Duskdale Wurm", "Phage the Untouchable", "Avenger of Zendikar", "Lord of the Pit",
               "Ancient Brontodon", "Ulamog's Crusher", "Sphinx of the Steel Wind", "Inkwell Leviathan"]
PASS1_SPLIT = {7: 5, 8: 2, 9: 1}          # batches per MV in pass 1 (about 120-140 cards each)
LAND_WORDS = re.compile(r"\b(island|mountain|swamp|plains|forest|basic land type|snow)", re.I)
FACE_KEYS = ("name", "mana_cost", "type_line", "oracle_text", "power", "toughness", "loyalty", "label",
             "flavor", "details")


def entry(c: dict) -> dict:
    e = {"name": c["name"], "oracle_id": c["oracle_id"], "mv": c["mv"],
         "faces": [{k: v for k, v in f.items() if k in FACE_KEYS} for f in c["faces"]]}
    if c.get("note"):
        e["momir_note"] = c["note"]
    return e


def write_jsonl(path: Path, rows) -> None:
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def read_jsonl(path: Path) -> list:
    return [json.loads(line) for line in path.open()]


def batches(rows: list, n: int) -> list:
    size = -(-len(rows) // n)
    return [rows[i * size:(i + 1) * size] for i in range(n)]


def hide(rows: list, extra: list, seed: int) -> list:
    rows, rnd = list(rows), random.Random(seed)
    for e in extra:
        rows.insert(rnd.randrange(len(rows) + 1), e)
    return rows


def cmd_export(a) -> None:
    db, d = CardDB(DB_PATH), Path(a.dir)
    d.mkdir(parents=True, exist_ok=True)
    cal = [entry(db.find(n)) for n in CALIBRATION]
    manifest, k = [], 0
    for mv in a.mv:
        cards = sorted((entry(c) for c in db.all() if c["mv"] == mv), key=lambda e: e["name"])
        for part in batches(cards, PASS1_SPLIT.get(mv, max(1, len(cards) // 120))):
            k += 1
            own = {e["oracle_id"] for e in part}
            write_jsonl(d / f"chunk{k}.jsonl", hide(part, [e for e in cal if e["oracle_id"] not in own], k))
            manifest.append((k, mv, len(part)))
            print(f"chunk{k}: MV {mv}, {len(part)} cards + calibration")
    json.dump({"calibration": CALIBRATION, "chunks": manifest}, (d / "manifest.json").open("w"))
    json.dump(sorted(c["oracle_id"] for c in db.all() if c["funny_set"]), (d / "funny_ids.json").open("w"))


def load_pass1(d: Path):
    man = json.load((d / "manifest.json").open())
    cards, p1 = {}, {}
    for k, mv, _ in man["chunks"]:
        for c, r in zip(read_jsonl(d / f"chunk{k}.jsonl"), json.load((d / f"ratings{k}.json").open())):
            assert r["oracle_id"] == c["oracle_id"], (k, c["name"])
            if c["mv"] == mv and c["oracle_id"] not in p1:
                cards[c["oracle_id"]] = c
                p1[c["oracle_id"]] = {"rating": r["rating"], "reason": r["reason"]}
    return cards, p1


def cmd_pass2(a) -> None:
    d = Path(a.dir)
    cards, _ = load_pass1(d)
    ids = sorted(cards)
    random.Random(2026).shuffle(ids)
    cal = [i for i in ids if cards[i]["name"] in CALIBRATION]
    rest = [cards[i] for i in ids if i not in cal]
    (d / "pass2").mkdir(exist_ok=True)
    for k, part in enumerate(batches(rest, 8), 1):
        write_jsonl(d / "pass2" / f"chunk{k}.jsonl", hide(part, [cards[i] for i in cal], 100 + k - 1))
        print(f"pass2 chunk{k}: {len(part) + len(cal)} cards")


def load_pass2(d: Path, cards: dict):
    p2, votes = {}, collections.defaultdict(list)
    for k in range(1, 9):
        for c, r in zip(read_jsonl(d / "pass2" / f"chunk{k}.jsonl"), json.load((d / "pass2" / f"ratings{k}.json").open())):
            assert r["oracle_id"] == c["oracle_id"], (k, c["name"])
            if c["name"] in CALIBRATION:
                votes[c["oracle_id"]].append(r["rating"])
            else:
                p2[c["oracle_id"]] = {"rating": r["rating"], "reason": r["reason"]}
    for oid, v in votes.items():
        p2[oid] = {"rating": collections.Counter(v).most_common(1)[0][0], "reason": "calibration majority"}
        print(f"calibration {cards[oid]['name']}: {dict(collections.Counter(v))}")
    return p2


def cmd_tiebreak(a) -> None:
    d = Path(a.dir)
    cards, p1 = load_pass1(d)
    p2 = load_pass2(d, cards)
    # Keep cards in pass 2 order (as the 2026-11-22 run did): the holistic step's shuffle
    # depends on it, so this reproduces that run's batches exactly.
    order = [c["oracle_id"] for k in range(1, 9) for c in read_jsonl(d / "pass2" / f"chunk{k}.jsonl")]
    cards = {o: cards[o] for o in dict.fromkeys(order)}
    agree = {o for o in p1 if p1[o]["rating"] == p2[o]["rating"]}
    print(f"agreement: {len(agree)}/{len(p1)} = {len(agree) / len(p1):.0%}")
    redo = sorted({o for o in p1 if o not in agree} |
                  {o for o in p1 if LAND_WORDS.search(p1[o]["reason"] + " " + p2[o]["reason"])})
    rows = [dict(cards[o], pass1=p1[o], pass2=p2[o]) for o in redo]
    random.Random(7).shuffle(rows)
    for k, part in enumerate(batches(rows, 4), 1):
        write_jsonl(d / f"tiebreak{k}.jsonl", part)
        print(f"tiebreak{k}: {len(part)}")
    json.dump({"cards": cards, "pass1": p1, "pass2": p2}, (d / "passes.json").open("w"), ensure_ascii=False)


def _merged(d: Path) -> tuple:
    p = json.load((d / "passes.json").open())
    cards, p1, p2 = p["cards"], p["pass1"], p["pass2"]
    final = {o: {"rating": p2[o]["rating"], "reason": p2[o]["reason"], "how": "agreed"}
             for o in cards if p1[o]["rating"] == p2[o]["rating"]}
    for k in range(1, 5):
        for c, r in zip(read_jsonl(d / f"tiebreak{k}.jsonl"), json.load((d / f"tiebreak{k}_out.json").open())):
            assert r["oracle_id"] == c["oracle_id"]
            final[c["oracle_id"]] = {"rating": r["rating"], "reason": r["reason"], "how": "tie-break"}
    return cards, final


def small_body(c: dict) -> bool:
    f = c["faces"][0]
    try:
        return int(f.get("power")) + int(f.get("toughness")) <= 2 * c["mv"] - 6
    except (TypeError, ValueError):
        return False


def cmd_holistic(a) -> None:
    d = Path(a.dir)
    cards, final = _merged(d)
    ids = [o for o in final if small_body(cards[o]) and final[o]["rating"] != "bad"]
    random.Random(11).shuffle(ids)
    for k, part in enumerate(batches(ids, 2), 1):
        write_jsonl(d / f"holistic{k}.jsonl", [dict(cards[o], current=final[o]) for o in part])
        print(f"holistic{k}: {len(part)}")


def cmd_final(a) -> None:
    d = Path(a.dir)
    cards, final = _merged(d)
    for k in (1, 2):
        for c, r in zip(read_jsonl(d / f"holistic{k}.jsonl"), json.load((d / f"holistic{k}_out.json").open())):
            assert r["oracle_id"] == c["oracle_id"]
            final[c["oracle_id"]] = {"rating": r["rating"], "reason": r["reason"], "how": "holistic"}
    funny = set(json.load((d / "funny_ids.json").open()))
    rows = sorted(({"name": cards[o]["name"], "oracle_id": o, "mv": cards[o]["mv"],
                    "pool": "funny" if o in funny else "serious", **final[o]} for o in final),
                  key=lambda r: (r["mv"], r["name"]))
    out = Path(a.out) if a.out else d / "final_ratings.json"
    out.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    tally = collections.defaultdict(collections.Counter)
    for r in rows:
        tally[(r["mv"], "all")][r["rating"]] += 1
        tally[(r["mv"], r["pool"])][r["rating"]] += 1
    print(f"{'MV':>3} {'pool':8} {'bad':>5} {'decent':>7} {'good':>5} {'total':>6}")
    for mv in sorted({r["mv"] for r in rows}):
        for pool in ("all", "serious", "funny"):
            c = tally[(mv, pool)]
            print(f"{mv:>3} {pool:8} {c['bad']:>5} {c['decent']:>7} {c['good']:>5} {sum(c.values()):>6}")
    print("decided by:", dict(collections.Counter(r["how"] for r in rows)), f"-> {out}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("export", cmd_export), ("pass2", cmd_pass2), ("tiebreak", cmd_tiebreak),
                     ("holistic", cmd_holistic), ("final", cmd_final)):
        s = sub.add_parser(name)
        s.add_argument("dir")
        if name == "export":
            s.add_argument("--mv", type=int, nargs="+", default=[7, 8, 9])
        if name == "final":
            s.add_argument("--out")
        s.set_defaults(fn=fn)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
