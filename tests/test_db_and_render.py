"""Database round-trip, uniform rolling, and slip rendering on a tiny synthetic pool."""

import collections
import random

import pytest
from PIL import Image

from momir import render
from momir.db import CardDB, write_db


def rec(oid, name, mv, text="", funny=0, layout="normal", faces=None):
    return {
        "oracle_id": oid, "name": name, "mv": mv, "layout": layout,
        "faces": faces or [{"name": name, "mana_cost": "{%d}" % mv, "type_line": "Creature — Test",
                            "oracle_text": text, "power": "1", "toughness": "1"}],
        "art_url": None, "artist": "Someone", "set_code": "tst", "set_type": "funny" if funny else "expansion",
        "scryfall_uri": None, "funny_set": funny, "vintage_banned": 0,
    }


@pytest.fixture()
def db(tmp_path):
    path = tmp_path / "t.db"
    write_db(path, [rec("a", "Alpha", 3), rec("b", "Beta", 3), rec("c", "Gamma", 3, funny=1),
                    rec("d", "Delta // Back", 1)], {"source": "test"})
    d = CardDB(path)
    yield d
    d.close()


def test_counts_cover_0_to_16(db):
    counts = db.counts()
    assert list(counts) == list(range(17))
    assert counts[3] == 3 and counts[14] == 0


def test_empty_mv_rolls_none(db):
    assert db.roll(14) is None


def test_roll_is_uniform_over_oracle_ids(db):
    rng = random.Random(1)
    hits = collections.Counter(db.roll(3, rng)["name"] for _ in range(3000))
    assert set(hits) == {"Alpha", "Beta", "Gamma"}
    assert all(800 < n < 1200 for n in hits.values())


def test_funny_toggle(db):
    assert db.counts("serious")[3] == 2


def test_find_matches_front_face_name(db):
    assert db.find("Delta")["name"] == "Delta // Back"


def test_slip_is_fixed_88mm_1bit(db):
    img = render.render_card(db.find("Alpha"), pool_size=3)
    assert img.mode == "1" and img.size == (384, render.SLIP_ROWS)


def test_long_text_reflows_and_never_truncates():
    text = "\n".join(["Whenever a creature enters, draw a card (This is reminder text that can go.)"] * 25)
    card = rec("x", "Wordy", 4, text=text)
    art = Image.new("1", (384, 280), 0)
    img = render.render_card(card, art=art)
    assert img.width == 384
    assert img.height >= render.SLIP_ROWS  # grows rather than cutting rules text


def test_short_card_with_art_fits_one_slip():
    card = rec("y", "Bear", 2, text="Trample")
    img = render.render_card(card, art=Image.new("1", (384, 280), 1))
    assert img.height == render.SLIP_ROWS


def test_no_creature_slip():
    img = render.render_no_creature(14)
    assert img.size == (384, render.SLIP_ROWS)


def test_symbol_wrap_keeps_cost_glued_to_punctuation():
    f = render.font(20)
    lines = render.wrap("{T}: Add {G}.", f, 1000)
    assert lines[0][0] == ("sym", "T") and lines[0][1] == ("txt", ":")


def test_footer_names_original_printing(tmp_path):
    card = dict(rec("a", "Alpha", 3), first_set_code="lea", first_set_name="Limited Edition Alpha",
                first_year=1993, first_rarity="rare")
    lines = render.footer_lines(card, 4533)
    assert lines[0] == "First printed: Limited Edition Alpha (LEA) 1993 · Rare"
    assert lines[-1] == "MOMIR TOKEN · MV 3 · 1 of 4,533"
    # Round-trips through the database too.
    write_db(tmp_path / "f.db", [card], {"source": "test"})
    assert CardDB(tmp_path / "f.db").get("a")["first_set_name"] == "Limited Edition Alpha"


def test_footer_without_original_printing():
    assert not render.footer_lines(rec("a", "Alpha", 3), None)[0].startswith("First printed")


def test_huge_mana_cost_moves_below_the_name():
    cost = "{B}" * 15  # B.F.M. (Big Furry Monster), right half
    h_huge, _ = render.header_block("B.F.M. (Big Furry Monster)", cost, 28)
    h_one, _ = render.header_block("B.F.M. (Big Furry Monster)", "", 28)
    assert h_huge > h_one                       # cost got its own line
    assert h_huge < 2.5 * h_one                 # and the name didn't wrap into extra lines
    img = render.render_card(rec("x", "B.F.M. (Big Furry Monster)", 15,
                                 faces=[{"name": "B.F.M. (Big Furry Monster)", "mana_cost": cost,
                                         "type_line": "Creature", "power": "99", "toughness": "99"}]))
    assert img.size == (384, 704)


def test_card_without_artist_prints_without_art():
    art = Image.new("1", (384, 300), 0)                      # solid black "art"
    with_artist = render.render_card(rec("a", "Alpha", 3), art)
    no_artist = render.render_card(dict(rec("a", "Alpha", 3), artist=None), art)
    black = lambda im: sum(1 for v in im.getdata() if v == 0)  # noqa: E731
    assert black(with_artist) > black(no_artist) + 384 * 250
