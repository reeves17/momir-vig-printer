"""Filter rules on synthetic Scryfall objects (no network or data needed)."""

from momir.pool import exclusion_reason, to_record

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


def test_alchemy_and_silver_border_excluded():
    assert exclusion_reason(card(legalities={"vintage": "not_legal"})) is not None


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
