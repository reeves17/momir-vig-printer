"""Filter rules on synthetic Scryfall objects (no network or data needed)."""

from datetime import date

from momir.pool import exclusion_reason, released_paper_ids, to_record

LEGAL = {"vintage": "legal"}


def card(**kw):
    base = {"oracle_id": "id", "name": "Test", "layout": "normal", "cmc": 2.0, "mana_cost": "{1}{G}",
            "type_line": "Creature — Bear", "oracle_text": "", "power": "2", "toughness": "2",
            "legalities": LEGAL, "games": ["paper"], "set_type": "expansion"}
    base.update(kw)
    return base


def test_plain_creature_in_pool():
    assert exclusion_reason(card()) is None


def test_games_field_is_ignored():
    # oracle_cards may represent a paper card by an MTGO-only printing (Palinchron).
    assert exclusion_reason(card(games=["mtgo"], digital=True)) is None


def test_alchemy_and_playtest_excluded():
    assert exclusion_reason(card(legalities={"vintage": "not_legal"})) is not None


def test_funny_paper_cards_kept_even_when_not_legal():
    silver = card(oracle_id="un", legalities={"vintage": "not_legal"}, set_type="funny")
    printings = [{"oracle_id": "un", "set": "ugl", "released_at": "1998-08-11"},
                 {"oracle_id": "alchemy", "set": "ymid", "released_at": "2021-12-09", "digital": True},
                 {"oracle_id": "preview", "set": "nau", "released_at": "2027-02-05"}]
    paper = released_paper_ids(printings, today=date(2026, 11, 22))
    assert paper == {"un"}
    assert exclusion_reason(silver, paper) is None
    assert to_record(silver)["funny_set"] == 1
    for oid in ("alchemy", "preview"):
        assert exclusion_reason(card(oracle_id=oid, legalities={"vintage": "not_legal"}), paper) is not None


def test_regular_card_reprinted_in_joke_set_is_not_funny():
    future_sight = {"first_set_code": "fut", "first_set_name": "Future Sight", "first_year": 2007,
                    "first_rarity": "rare", "first_set_type": "expansion"}
    assert to_record(card(set_type="funny"), future_sight)["funny_set"] == 0
    unfinity = dict(future_sight, first_set_code="unf", first_set_type="funny")
    assert to_record(card(), unfinity)["funny_set"] == 1


def test_unstable_hosts_in_augments_out():
    assert exclusion_reason(card(layout="host")) is None
    assert exclusion_reason(card(layout="augment")) == "layout:augment"


def test_fractional_mana_value_excluded():
    # Little Girl costs {HW}: MV 1/2, which no X can equal.
    assert exclusion_reason(card(cmc=0.5, mana_cost="{HW}")) == "fractional mana value (no X matches)"


def test_banned_cards_stay():
    assert exclusion_reason(card(legalities={"vintage": "banned"})) is None
    assert to_record(card(legalities={"vintage": "banned"}))["vintage_banned"] == 1


def test_non_card_layouts_excluded():
    for layout in ("token", "double_faced_token", "art_series", "vanguard", "emblem", "front_card"):
        assert exclusion_reason(card(layout=layout)) == f"layout:{layout}"


def test_back_face_only_creature_excluded():
    c = card(layout="transform", type_line="Land // Legendary Creature — Demon", card_faces=[
        {"name": "Westvale Abbey", "type_line": "Land", "mana_cost": ""},
        {"name": "Ormendahl", "type_line": "Legendary Creature — Demon", "power": "9", "toughness": "7"},
    ])
    assert exclusion_reason(c) == "back-face-only creature"


def test_meld_result_excluded_but_meld_part_kept():
    result = card(name="Brisela", layout="meld", cmc=11.0,
                  all_parts=[{"name": "Brisela", "component": "meld_result"},
                             {"name": "Bruna", "component": "meld_part"}])
    part = card(name="Bruna", layout="meld", cmc=7.0,
                all_parts=[{"name": "Brisela", "component": "meld_result"},
                           {"name": "Bruna", "component": "meld_part"}])
    assert exclusion_reason(result) == "meld result"
    assert exclusion_reason(part) is None


def test_transform_prints_both_faces():
    c = card(layout="transform", name="Delver // Insectile", cmc=1.0, power=None, toughness=None,
             type_line="Creature — Human Wizard // Creature — Human Insect", card_faces=[
                 {"name": "Delver", "type_line": "Creature — Human Wizard", "mana_cost": "{U}",
                  "power": "1", "toughness": "1", "image_uris": {"art_crop": "front.jpg"}},
                 {"name": "Insectile", "type_line": "Creature — Human Insect", "mana_cost": "",
                  "oracle_text": "Flying", "power": "3", "toughness": "2"},
             ])
    rec = to_record(c)
    assert [f["name"] for f in rec["faces"]] == ["Delver", "Insectile"]
    assert rec["faces"][1]["label"] == "TRANSFORMS INTO"
    assert "mana_cost" not in rec["faces"][1]
    assert rec["art_url"] == "front.jpg"
    assert rec["mv"] == 1


def test_mdfc_and_adventure_print_front_only():
    mdfc = card(layout="modal_dfc", card_faces=[
        {"name": "Front", "type_line": "Creature — Elf", "mana_cost": "{G}"},
        {"name": "Back", "type_line": "Land", "mana_cost": ""}])
    adv = card(layout="adventure", name="Giant // Stomp", cmc=3.0, card_faces=[
        {"name": "Giant", "type_line": "Creature — Giant", "mana_cost": "{2}{R}"},
        {"name": "Stomp", "type_line": "Instant — Adventure", "mana_cost": "{1}{R}"}],
        power="4", toughness="3", image_uris={"art_crop": "a.jpg"})
    assert [f["name"] for f in to_record(mdfc)["faces"]] == ["Front"]
    rec = to_record(adv)
    assert [f["name"] for f in rec["faces"]] == ["Giant"]
    assert (rec["faces"][0]["power"], rec["faces"][0]["toughness"]) == ("4", "3")  # P/T lives at root
    assert rec["mv"] == 3


def test_x_cost_counts_as_zero():
    assert to_record(card(cmc=0.0, mana_cost="{X}{X}"))["mv"] == 0


# ---------------------------------------------------------------- original printing

from momir.pool import first_printed_text, original_printings  # noqa: E402


def printing(set_code, released, **kw):
    base = {"oracle_id": "id", "set": set_code, "set_name": set_code.upper() + " Set", "set_type": "expansion",
            "released_at": released, "rarity": "rare", "collector_number": "1"}
    base.update(kw)
    return base


def test_original_printing_is_the_earliest():
    got = original_printings([printing("new", "2020-01-01", rarity="mythic"), printing("old", "1999-06-07")])
    assert got["id"] == {"first_set_code": "old", "first_set_name": "OLD Set", "first_year": 1999,
                         "first_rarity": "rare", "first_set_type": "expansion"}


def test_digital_printings_are_skipped():
    got = original_printings([printing("me1", "1990-01-01", digital=True), printing("uds", "1999-06-07")])
    assert got["id"]["first_set_code"] == "uds"


def test_real_set_beats_an_earlier_promo():
    got = original_printings([printing("pwar", "2019-04-27", set_type="promo"),
                              printing("prm", "2019-04-20", promo=True),
                              printing("war", "2019-05-03", rarity="uncommon")])
    assert got["id"]["first_set_code"] == "war"


def test_promo_long_before_any_set_is_the_original():
    got = original_printings([printing("pdrc", "1994-07-15", set_type="promo", rarity="special"),
                              printing("mb2", "2024-08-02")])
    assert got["id"]["first_set_code"] == "pdrc"


def test_convention_preview_months_before_set_gives_way_to_set():
    got = original_printings([printing("purl", "2025-07-24", set_type="promo", promo=True),
                              printing("tla", "2025-11-21")])
    assert got["id"]["first_set_code"] == "tla"


def test_promo_only_card_falls_back_to_its_promo():
    got = original_printings([printing("pdrc", "1994-07-15", set_type="promo", rarity="special")])
    assert got["id"]["first_set_code"] == "pdrc"


def test_to_record_carries_original_printing():
    first = {"first_set_code": "uds", "first_set_name": "Urza's Destiny", "first_year": 1999, "first_rarity": "rare"}
    r = to_record(card(set="ema", released_at="2016-06-10"), first)
    assert r["first_set_code"] == "uds" and r["set_code"] == "ema"


def test_to_record_falls_back_to_own_paper_printing():
    r = to_record(card(set="m10", set_name="Magic 2010", released_at="2009-07-17", rarity="common"))
    assert (r["first_set_code"], r["first_year"], r["first_rarity"]) == ("m10", 2009, "common")
    assert to_record(card(released_at=None))["first_set_code"] is None


def test_digital_only_card_falls_back_to_digital_printing():
    got = original_printings([printing("unf", "2022-10-07", digital=True, rarity="common")])
    assert got["id"]["first_set_code"] == "unf"


def test_first_printed_text():
    assert first_printed_text({"first_set_name": "Urza's Destiny", "first_set_code": "uds", "first_year": 1999,
                               "first_rarity": "mythic"}) == "Urza's Destiny (UDS) 1999 · Mythic Rare"
    assert first_printed_text({"first_set_name": None}) is None


def test_yearly_promo_dated_january_first_gives_way_to_that_years_set():
    got = original_printings([printing("f13", "2013-01-01", set_type="promo", promo=True),
                              printing("dgm", "2013-05-03", rarity="uncommon")])
    assert got["id"]["first_set_code"] == "dgm"
