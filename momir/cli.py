"""Command line: build the card index and art on a PC, and dry-run slips as PNGs.

    momir build-data            download oracle_cards + default_cards, filter, write data/momir.db, verify
    momir verify                re-run checks (--update-snapshot to accept new counts)
    momir counts                per-MV pool sizes
    momir build-art             fetch + pre-dither art crops (--mv, --limit, --redither)
    momir roll 4                roll a random MV-4 creature and save its slip PNG
    momir render "Card Name"    render a specific card
    momir samples               render the edge-case set into data/samples/

On the Pi (or with --mock on a computer):
    momir run                   the Momir box: knob, display, printer
    momir print 4               roll one MV-4 creature and print it (bench test; --pool funny)
    momir print-test            print a heat/density test pattern
    momir display-test          show 123456 and every digit on the TM1637
    momir status [--print]      health report: Wi-Fi, address, power, read-only mode, code
"""

from __future__ import annotations

import argparse
import collections
import random
import secrets
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from . import art, fixes, paths, pool, render, scryfall, verify
from . import config as configmod
from .db import POOL_MODES, CardDB, write_db


def _progress(stage: str, done: int, total: int) -> None:
    if total and (done == total or done % 250 == 0):
        print(f"  {stage}: {done}/{total}", flush=True)


def _bulk(kind: str, offline: bool, force: bool):
    """(path, updated) of the newest bulk file of `kind`, downloading it unless offline."""
    if offline:
        src = scryfall.latest_cached_bulk(paths.CACHE_DIR, kind)
        if src is None:
            raise SystemExit(f"no cached {kind} bulk file; run without --offline")
        return src, src.name.split("-")[-1].split(".")[0]
    info = scryfall.bulk_info(kind)
    print(f"{kind} updated {info['updated_at']} ({info['compressed_size'] / 1e6:.1f} MB)", flush=True)
    return scryfall.download_bulk(paths.CACHE_DIR, kind, force=force), info["updated_at"]


def cmd_build_data(a) -> int:
    src, updated = _bulk("oracle_cards", a.offline, a.force_download)
    prints_src, _ = _bulk("default_cards", a.offline, a.force_download)
    t0 = time.monotonic()
    print(f"reading {prints_src.name} for original printings and paper releases", flush=True)
    paper_ids: set = set()
    un_ids: set = set()

    def note_paper_cards(printings):
        for c in printings:
            paper_ids.update(pool.released_paper_ids([c]))
            un_ids.update(pool.un_set_ids([c]))
            yield c

    originals = pool.original_printings(note_paper_cards(scryfall.iter_bulk(prints_src)))
    print(f"reading {src.name}", flush=True)
    reasons = collections.Counter()
    records = []
    for card in scryfall.iter_bulk(src):
        r = pool.exclusion_reason(card, paper_ids)
        reasons[r or "in pool"] += 1
        if r is None:
            oid = card["oracle_id"]
            records.append(pool.to_record(card, originals.get(oid)))
    records = fixes.apply(records, un_ids)
    write_db(paths.DB_PATH, records, {
        "source": src.name,
        "printings_source": prints_src.name,
        "bulk_updated_at": updated,
        "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    })
    print(f"wrote {paths.DB_PATH} with {len(records):,} creatures in {time.monotonic() - t0:.1f}s")
    no_first = [r["name"] for r in records if not r["first_set_code"]]
    if no_first:
        print(f"  no original printing found for {len(no_first)}: {no_first[:5]}")
    for reason, n in reasons.most_common():
        print(f"  {n:>6,}  {reason}")
    return cmd_verify(argparse.Namespace(update_snapshot=False))


def cmd_verify(a) -> int:
    db = CardDB(paths.DB_PATH)
    _print_counts(db)
    errors = verify.check_invariants(db)
    if a.update_snapshot:
        if errors:
            print("refusing to update snapshot while invariants fail", file=sys.stderr)
        else:
            snap = verify.write_snapshot(db, paths.SNAPSHOT_PATH)
            print(f"snapshot updated: {snap['total']:,} creatures from {snap['source']}")
    else:
        snap_errors = verify.compare_snapshot(db, verify.load_snapshot(paths.SNAPSHOT_PATH))
        errors += snap_errors
    if errors:
        print("\nCHECKS FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("\nall checks passed")
    return 0


def _print_counts(db: CardDB) -> None:
    counts = db.counts()
    snap = verify.load_snapshot(paths.SNAPSHOT_PATH).get("counts", {})
    print(f"\n{'MV':>3} {'creatures':>9} {'snapshot':>9}")
    for mv, n in counts.items():
        s = snap.get(str(mv))
        print(f"{mv:>3} {n:>9,} {'' if s is None else format(s, ','):>9}")
    print(f"{'all':>3} {sum(counts.values()):>9,}")


def cmd_counts(a) -> int:
    _print_counts(CardDB(paths.DB_PATH))
    return 0


def cmd_build_art(a) -> int:
    db = CardDB(paths.DB_PATH)
    cards = db.all()
    if a.mv is not None:
        cards = [c for c in cards if c["mv"] in a.mv]
    if a.name:
        found = [db.find(n) for n in a.name]
        missing = [n for n, c in zip(a.name, found) if c is None]
        if missing:
            print(f"not in pool: {missing}", file=sys.stderr)
        cards = [c for c in found if c is not None]
    if a.trimmed:
        cards = [c for c in cards if c.get("art_trim")]
    if a.limit:
        cards = cards[: a.limit]
    print(f"art for {len(cards):,} cards -> {paths.ART_DIR}")
    settings = art.DitherSettings(gamma=a.gamma, algorithm=a.algorithm)
    res = art.build_art(cards, paths.ART_SRC_DIR, paths.ART_DIR, settings,
                        redither=a.redither, download_workers=a.workers, progress=_progress)
    print(f"downloaded {res['downloaded']:,}, dithered {res['dithered']:,}, failed {len(res['failed'])}")
    for name, err in res["failed"][:20]:
        print(f"  {name}: {err}")
    return 1 if res["failed"] else 0


def _save(img, out: Path, scale: int) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    (render.preview(img, scale) if scale > 1 else img).save(out)
    print(f"{out}  ({img.width}x{img.height} dots, {img.height / 8:.0f} mm)")


def _slip(db: CardDB, card: dict, no_art: bool):
    art_img = None if no_art else render.load_art(art.art_key(card))
    return render.render_card(card, art_img, pool_size=len(db.ids_for_mv(card["mv"])))


def cmd_roll(a) -> int:
    db = CardDB(paths.DB_PATH)
    rng = random.Random(a.seed) if a.seed is not None else secrets.SystemRandom()
    card = db.roll(a.mv, rng)
    if card is None:
        print(f"MV {a.mv}: no creature")
        img = render.render_no_creature(a.mv)
        name = f"mv{a.mv}-none"
    else:
        print(f"MV {a.mv}: {card['name']}")
        img = _slip(db, card, a.no_art)
        name = f"mv{a.mv}-{_slug(card['name'])}"
    _save(img, a.out or paths.SAMPLES_DIR / f"{name}.png", a.scale)
    return 0


def cmd_render(a) -> int:
    db = CardDB(paths.DB_PATH)
    card = db.find(a.name)
    if card is None:
        print(f"not in pool: {a.name}", file=sys.stderr)
        return 1
    _save(_slip(db, card, a.no_art), a.out or paths.SAMPLES_DIR / f"{_slug(card['name'])}.png", a.scale)
    return 0


SAMPLE_NAMES = [
    "Walking Ballista", "Delver of Secrets", "Akki Lavarunner", "Bonecrusher Giant",
    "Emrakul, the Promised End", "Draco", "Asmoranomardicadaistinaculdacar", "Hanweir Garrison",
]


def cmd_samples(a) -> int:
    db = CardDB(paths.DB_PATH)
    out_dir = a.out_dir or paths.SAMPLES_DIR
    cards = [db.find(n) for n in SAMPLE_NAMES]
    # Stress test: the creature with the most rules text.
    longest = db.con.execute("SELECT oracle_id FROM cards ORDER BY length(faces) DESC LIMIT 1").fetchone()[0]
    cards.append(db.get(longest))
    for card in cards:
        if card is None:
            continue
        _save(_slip(db, card, a.no_art), out_dir / f"mv{card['mv']}-{_slug(card['name'])}.png", a.scale)
    _save(render.render_no_creature(14), out_dir / "mv14-none.png", a.scale)
    return 0


def _slug(name: str) -> str:
    return "".join(ch.lower() if ch.isalnum() else "-" for ch in name.split(" // ")[0]).strip("-")[:40]


# --------------------------------------------------------------------------- hardware (Pi) commands


def _printer(cfg, mock: bool):
    from .printer import EscPosPrinter, PreviewPrinter, PrinterSettings, SerialTransport
    if mock:
        return PreviewPrinter(paths.SAMPLES_DIR / "printed")
    settings = PrinterSettings(band_rows=cfg.band_rows, feed_lines=cfg.feed_lines,
                               max_rows_per_sec=cfg.max_rows_per_sec, heat=cfg.heat, density=cfg.density)
    return EscPosPrinter(SerialTransport(cfg.port, cfg.baud), settings)


def _display(cfg, mock: bool):
    from .display import ConsoleDisplay, gpio_tm1637
    if mock:
        return ConsoleDisplay()
    return gpio_tm1637(cfg.tm1637_clk, cfg.tm1637_dio, cfg.brightness, cfg.digit_order)


def cmd_run(a) -> int:
    import logging
    import queue

    from .app import MomirApp, system_shutdown
    from .controls import KEY_HELP, GpioKnob, KeyboardKnob

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg = configmod.load(a.config)
    events = queue.Queue()
    display = _display(cfg, a.mock)
    display.show("boot")
    printer = _printer(cfg, a.mock)
    if a.mock:
        knob = KeyboardKnob(events)
        print(KEY_HELP, flush=True)
    else:
        knob = GpioKnob(events, cfg.encoder_clk, cfg.encoder_dt, cfg.encoder_sw,
                        cfg.hold_s, cfg.off_s, cfg.encoder_reverse)
    shutdown = (lambda: print("(mock) would shut down", flush=True)) if a.mock else system_shutdown(cfg.shutdown_command)
    app = MomirApp(CardDB(paths.DB_PATH), printer, display, start_mv=cfg.start_mv,
                   pool=a.pool or cfg.pool, art=cfg.art, fixed_length=cfg.fixed_length,
                   lockout_s=cfg.lockout_s, hold_s=cfg.hold_s, off_s=cfg.off_s, shutdown=shutdown,
                   baud=cfg.baud)
    try:
        app.run(events)
    except KeyboardInterrupt:
        pass
    finally:
        knob.close()
        if not app.shutting_down:   # leave "OFF" showing while the Pi powers down
            display.close()
        printer.close()
    return 0


def cmd_print(a) -> int:
    from .app import MomirApp
    cfg = configmod.load(a.config)
    from .display import ConsoleDisplay
    printer = _printer(cfg, a.mock)
    app = MomirApp(CardDB(paths.DB_PATH), printer, ConsoleDisplay(), start_mv=a.mv,
                   pool=a.pool or cfg.pool, art=cfg.art and not a.no_art,
                   fixed_length=cfg.fixed_length, threaded=False)
    t0 = time.monotonic()
    app.print_random()
    print(f"{app.last_name}: sent in {time.monotonic() - t0:.1f}s")
    if a.mock:
        print(f"saved {printer.printed[-1]}")
    printer.close()
    return 0


def cmd_print_test(a) -> int:
    from .printer import test_pattern
    cfg = configmod.load(a.config)
    printer = _printer(cfg, a.mock)
    t0 = time.monotonic()
    printer.print_image(test_pattern())
    print(f"test pattern sent in {time.monotonic() - t0:.1f}s (baud {cfg.baud})")
    if a.mock:
        print(f"saved {printer.printed[-1]}")
    printer.close()
    return 0


def cmd_status(a) -> int:
    from . import status
    cfg = configmod.load(a.config)
    db = CardDB(paths.DB_PATH) if paths.DB_PATH.exists() else None
    clock, sections = status.gather(db, a.pool or cfg.pool, cfg.baud)
    print(status.as_text(clock, sections))
    if a.print:
        printer = _printer(cfg, a.mock)
        printer.print_image(render.render_status(clock, sections))
        if a.mock:
            print(f"saved {printer.printed[-1]}")
        printer.close()
    return 0


def cmd_display_test(a) -> int:
    from .display import SEGMENTS, encode
    cfg = configmod.load(a.config)
    d = _display(cfg, a.mock)
    d.show("123456")
    print("showing 123456 - if the digits are out of order, set [display] digit_order")
    time.sleep(3)
    if hasattr(d, "write_raw"):
        for seg in (0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80):
            d.write_raw([seg] * len(cfg.digit_order))
            time.sleep(0.4)
    for text in (" 3.4533", "16.   1", "14.  --", "PrInt", "rEPr", " OFF"):
        d.show(text)
        time.sleep(1.0)
    d.close()
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="momir", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("build-data", help="download Scryfall bulk data, filter it into data/momir.db")
    s.add_argument("--force-download", action="store_true")
    s.add_argument("--offline", action="store_true", help="use the newest cached bulk file")
    s.set_defaults(fn=cmd_build_data)

    s = sub.add_parser("verify", help="check invariants and per-MV count snapshot")
    s.add_argument("--update-snapshot", action="store_true")
    s.set_defaults(fn=cmd_verify)

    s = sub.add_parser("counts", help="print per-MV pool sizes")
    s.set_defaults(fn=cmd_counts)

    s = sub.add_parser("build-art", help="download and pre-dither art crops")
    s.add_argument("--mv", type=int, nargs="+", help="only these mana values")
    s.add_argument("--name", action="append", help="only this card (repeatable)")
    s.add_argument("--limit", type=int)
    s.add_argument("--workers", type=int, default=4, help="parallel downloads (default 4)")
    s.add_argument("--redither", action="store_true", help="re-dither existing source art")
    s.add_argument("--trimmed", action="store_true",
                   help="only cards whose art is trimmed (playtest frames); use with --redither after changing the trim")
    s.add_argument("--gamma", type=float, default=art.DitherSettings.gamma)
    s.add_argument("--algorithm", choices=["atkinson", "floyd-steinberg"], default="atkinson")
    s.set_defaults(fn=cmd_build_art)

    for name, fn in (("roll", cmd_roll), ("render", cmd_render), ("samples", cmd_samples)):
        s = sub.add_parser(name)
        if name == "roll":
            s.add_argument("mv", type=int)
            s.add_argument("--seed", type=int)
        if name == "render":
            s.add_argument("name")
        if name == "samples":
            s.add_argument("--out-dir", type=Path)
        else:
            s.add_argument("--out", type=Path)
        s.add_argument("--no-art", action="store_true")
        s.add_argument("--scale", type=int, default=1, help="upscale PNG for on-screen viewing")
        s.set_defaults(fn=fn)

    for name, fn, help_ in (("run", cmd_run, "run the Momir box (knob, display, printer)"),
                            ("print", cmd_print, "roll one creature and print it"),
                            ("print-test", cmd_print_test, "print a heat/density test pattern"),
                            ("status", cmd_status, "show the box's health report (--print for a slip)"),
                            ("display-test", cmd_display_test, "exercise the TM1637 display")):
        s = sub.add_parser(name, help=help_)
        if name == "print":
            s.add_argument("mv", type=int)
            s.add_argument("--no-art", action="store_true")
        if name == "status":
            s.add_argument("--print", action="store_true", help="also print it as a slip")
        if name in ("run", "print", "status"):
            s.add_argument("--pool", choices=POOL_MODES,
                           help="cards to draw from (default: pool in momir.ini, else both)")
        s.add_argument("--mock", action="store_true",
                       help="no hardware: keyboard knob, console display, slips saved as PNGs")
        s.add_argument("--config", type=Path, help="INI file (default momir.ini or $MOMIR_CONFIG)")
        s.set_defaults(fn=fn)

    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
