"""Card-by-card fixes for funny cards, and the general print fixes they came with."""

from PIL import Image

from momir import art, fixes, pool, render


def rec(name, mv=3, oid=None, **face):
    f = {"name": name, "type_line": "Creature — Test"}
    f.update(face)
    return {"oracle_id": oid or name, "name": name, "mv": mv, "layout": "normal", "faces": [f],
            "art_url": f"https://img/{oid or name}.jpg", "artist": "A", "funny_set": 1,
            "art_id": None, "art_trim": None, "note": None}


def test_bfm_halves_become_one_slip():
    left = rec(fixes.BFM, 15, "left", oracle_text="You must cast both B.F.M. cards to put")
    right = rec(fixes.BFM, 15, "right", mana_cost="{B}" * 15, power="99", toughness="99")
    out = fixes.apply([left, rec("Other"), right])
    bfm = [r for r in out if r["name"] == fixes.BFM]
    assert len(out) == 2 and len(bfm) == 1
    face = bfm[0]["faces"][0]
    assert face["mana_cost"] == "{B}" * 15 and (face["power"], face["toughness"]) == ("99", "99")
    assert "B.F.M. onto the battlefield. If one B.F.M. card leaves the battlefield" in face["oracle_text"]
    assert bfm[0]["art_url"] == "https://img/left.jpg https://img/right.jpg"   # painting, left then right
    assert bfm[0]["note"].startswith("this token is the whole B.F.M.")


def test_curve_filler_at_every_mv_1_to_9():
    out = fixes.apply([rec(fixes.CURVE_FILLER, 0, "ccf", power="*", toughness="*",
                           oracle_text="During deckbuilding, choose a number from one to nine.")])
    assert [r["mv"] for r in out] == list(range(1, 10))
    five = out[4]
    assert five["oracle_id"] == "ccf#5" and five["art_id"] == "ccf"
    assert five["faces"][0]["mana_cost"] == "{5}" and five["faces"][0]["power"] == "5"
    assert five["note"] == "the number chosen is 5."
    assert out[0]["faces"][0]["power"] == "1"          # variants don't share face dicts


def test_funny_pool_keeps_un_sets_and_listed_silly_cards_only():
    un_card = dict(rec("Mesa Chicken", 2, "un"), funny_set=1)
    silly = dict(rec("Fruitcake Elemental", 3, "fc"), funny_set=1)
    plain = dict(rec("Maular, the Next Evolution", 7, "maular"), funny_set=1)
    serious = dict(rec("Grizzly Bears", 2, "bears"), funny_set=0)
    curve = dict(rec("Common Curve Filler", 0, "ccf"), funny_set=1)
    keep = {"Fruitcake Elemental": "pass the fruitcake", "Common Curve Filler": "write a number"}
    out = fixes.funny_filter([un_card, silly, plain, serious, curve], {"un"}, keep)
    assert [r["name"] for r in out] == ["Mesa Chicken", "Fruitcake Elemental", "Grizzly Bears", "Common Curve Filler"]
    variants = fixes.expand_curve_filler([curve])
    assert len(fixes.funny_filter(variants, set(), keep)) == 9        # variants match by name


def test_excluded_cards_are_dropped():
    out = fixes.apply([rec("Doctor Strange, Master of Magic", 4), rec("Mesa Chicken", 2)])
    assert [r["name"] for r in out] == ["Mesa Chicken"]


def test_notes_and_mv_moves():
    out = fixes.apply([rec("Awoken Nephilim", 0), rec("Inspirational Antelope", 2), rec("Mesa Chicken", 2),
                       rec("Enolc, Perfect Clone", 0)])
    by = {r["name"]: r for r in out}
    assert by["Awoken Nephilim"]["mv"] == 5 and "Guildpact" in by["Awoken Nephilim"]["note"]
    assert by["Inspirational Antelope"]["note"].startswith("choose the keyword")
    assert by["Mesa Chicken"]["note"] is None
    assert by["Enolc, Perfect Clone"]["mv"] == 0 and "It's a 0/0 and dies" in by["Enolc, Perfect Clone"]["note"]


def test_flavor_and_details_only_when_rules_refer_to_them():
    parrot = {"oracle_id": "p", "name": "Parrot", "type_line": "Creature", "cmc": 2,
              "oracle_text": "Sacrifice this unless you say its flavor text.", "flavor_text": "Polly!",
              "legalities": {"vintage": "not_legal"}}
    knight = {"oracle_id": "k", "name": "Knight", "type_line": "Creature", "cmc": 3,
              "oracle_text": "Power equals the number of Order of the Widget watermarks.",
              "watermark": "orderofthewidget", "flavor_text": "unrelated", "collector_number": "13"}
    assert pool.to_record(parrot)["faces"][0]["flavor"] == "Polly!"
    k = pool.to_record(knight)["faces"][0]
    assert k["details"] == "Watermark: Order of the Widget" and "flavor" not in k


def test_playtest_art_is_trimmed():
    c = {"oracle_id": "t", "name": "T", "type_line": "Creature", "cmc": 1, "promo_types": ["playtest"]}
    assert pool.to_record(c)["art_trim"] == pool.PLAYTEST_ART_TRIM
    assert pool.to_record(dict(c, promo_types=[]))["art_trim"] is None
    im = Image.new("L", (626, 457))
    assert art.trim_image(im, pool.PLAYTEST_ART_TRIM).size == (514, 338)


def test_side_by_side_art(tmp_path):
    a, b = tmp_path / "a.jpg", tmp_path / "b.jpg"
    Image.new("RGB", (100, 50), "red").save(a)
    Image.new("RGB", (200, 100), "blue").save(b)
    out = art.combine_side_by_side([a, b], tmp_path / "ab.jpg")
    assert Image.open(out).size == (200, 50)


def test_reminder_strip_keeps_stat_parentheses():
    text = "Stage 1 — (1/4)\nStage 2 — (4/1) Evolve (Whenever a creature enters...)"
    assert render._strip_reminder(text) == "Stage 1 — (1/4)\nStage 2 — (4/1) Evolve"


def test_note_flavor_and_details_make_the_slip_taller():
    base = rec("Card", oracle_text="Flying")
    plain = render.render_card(base, fixed_length=False)
    extra = dict(base, note="choose something.", faces=[dict(base["faces"][0], flavor="Polly!", details="Border: silver")])
    assert render.render_card(extra, fixed_length=False).height > plain.height + 60


def test_phyrexian_mana_symbol_renders():
    img = render.render_card(rec("Kozilek", mana_cost="{8}{C/P}{C/P}"), fixed_length=False)
    assert img.width == 384


def test_build_art_recombines_over_an_old_single_half(tmp_path, monkeypatch):
    # An install from before the B.F.M. merge has one half cached under the merged card's name.
    src, out = tmp_path / "src", tmp_path / "art"
    src.mkdir()
    Image.new("RGB", (100, 80), "white").save(src / "bfm.jpg")
    colors = {"https://img/l.jpg": "black", "https://img/r.jpg": "white"}

    def fake_download(url, dest):
        Image.new("RGB", (100, 80), colors[url]).save(dest)
        return dest
    monkeypatch.setattr(art, "_download", fake_download)
    card = {"oracle_id": "bfm", "name": "B.F.M.", "art_url": "https://img/l.jpg https://img/r.jpg"}
    res = art.build_art([card], src, out, dither_workers=1)
    assert res["failed"] == [] and res["dithered"] == 1
    assert Image.open(src / "bfm.jpg").size == (200, 80)      # both halves now
    again = art.build_art([card], src, out, dither_workers=1)
    assert again["dithered"] == 0                             # nothing to redo the second time
