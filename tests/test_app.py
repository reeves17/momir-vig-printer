import random

import pytest

from momir import config as configmod
from momir.app import MomirApp
from momir.controls import Event, classify_release
from momir.db import CardDB, write_db


def rec(oid, name, mv):
    return {"oracle_id": oid, "name": name, "mv": mv, "layout": "normal",
            "faces": [{"name": name, "mana_cost": "{%d}" % mv, "type_line": "Creature — Test",
                       "oracle_text": "Flying", "power": "1", "toughness": "1"}],
            "art_url": None, "artist": "A", "set_code": "tst", "set_type": "expansion",
            "scryfall_uri": None, "funny_set": 0, "vintage_banned": 0}


class FakePrinter:
    def __init__(self):
        self.images = []

    def print_image(self, img):
        self.images.append(img)

    def close(self):
        pass


class FakeDisplay:
    def __init__(self):
        self.shown = []

    def show(self, text):
        self.shown.append(text)

    def close(self):
        pass


class Clock:
    def __init__(self):
        self.t = 100.0

    def __call__(self):
        return self.t


@pytest.fixture()
def app(tmp_path):
    path = tmp_path / "t.db"
    write_db(path, [rec("a", "Alpha", 3), rec("b", "Beta", 3), rec("c", "Gamma", 16)], {"source": "t"})
    clock = Clock()
    shutdowns = []
    a = MomirApp(CardDB(path), FakePrinter(), FakeDisplay(), start_mv=3, art=False, lockout_s=2.0,
                 shutdown=lambda: shutdowns.append(1), rng=random.Random(0), clock=clock, threaded=False)
    a.test_clock, a.test_shutdowns = clock, shutdowns
    return a


def test_starts_showing_mv_and_pool(app):
    assert app.display.shown[-1] == " 3.   2"


def test_turn_clamps_to_0_16(app):
    for _ in range(30):
        app.handle(Event("turn", +1))
    assert app.mv == 16 and app.display.shown[-1] == "16.   1"
    for _ in range(30):
        app.handle(Event("turn", -1))
    assert app.mv == 0 and app.display.shown[-1] == " 0.  --"


def test_press_prints_and_lockout_blocks_double_press(app):
    app.handle(Event("press"))
    assert len(app.printer.images) == 1 and app.last_name in ("Alpha", "Beta")
    app.handle(Event("press"))                 # same instant: ignored
    assert len(app.printer.images) == 1
    app.test_clock.t += 2.5
    app.handle(Event("press"))
    assert len(app.printer.images) == 2


def test_empty_mv_prints_no_creature_slip(app):
    app.mv = 14
    app.handle(Event("press"))
    assert len(app.printer.images) == 1 and "no creature" in app.last_name


def test_hold_reprints_last_slip(app):
    app.handle(Event("hold"))                  # nothing printed yet: no-op
    assert app.printer.images == []
    app.handle(Event("press"))
    app.test_clock.t += 3
    app.handle(Event("hold"))
    assert len(app.printer.images) == 2 and app.printer.images[0] is app.printer.images[1]


def test_display_returns_to_mv_after_print(app):
    app.handle(Event("press"))
    assert "PrInt" in app.display.shown and app.display.shown[-1] == " 3.   2"


def test_long_hold_shuts_down(app):
    app.handle(Event("holding", 5.5))
    assert app.display.shown[-1] == " OFF"
    app.handle(Event("off"))
    assert app.test_shutdowns == [1] and not app.running and app.shutting_down


def test_print_failure_shows_error_and_recovers(app):
    def boom(img):
        raise IOError("serial unplugged")
    app.printer.print_image = boom
    app.handle(Event("press"))
    assert app.display.shown[-1] == " Err" and not app.busy


def test_classify_release():
    assert classify_release(0.2, 1.5, 5).kind == "press"
    assert classify_release(2.0, 1.5, 5).kind == "hold"
    assert classify_release(6.0, 1.5, 5).kind == "off"


def test_config_overrides(tmp_path):
    ini = tmp_path / "m.ini"
    ini.write_text("[printer]\nbaud = 115200\nheat = 11, 120, 40\n[display]\ndigit_order = 0 1 2 3 4 5\n"
                   "[app]\nshutdown_command = sudo systemctl poweroff\n")
    cfg = configmod.load(ini)
    assert cfg.baud == 115200 and cfg.heat == (11, 120, 40)
    assert cfg.digit_order == [0, 1, 2, 3, 4, 5]
    assert cfg.shutdown_command == ["sudo", "systemctl", "poweroff"]
    assert cfg.port == "/dev/serial0"          # untouched default
