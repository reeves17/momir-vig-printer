# Momir Vig printer

A device for Magic: The Gathering's **Momir Basic** format: choose a mana value, and it prints a
random creature card with that mana value on a 58 mm thermal printer, as the token you create.

Background research and the build plan are in
[reports/Momir Vig printer build guide.md](reports/Momir%20Vig%20printer%20build%20guide.md).
Setting up the Pi: [docs/pi-setup.md](docs/pi-setup.md). The hardware plan (Pi 4 and printer in one box, two wall plugs) and the shopping list with
links and wiring are in [docs/hardware.md](docs/hardware.md). Case notes and remixes are in [cad/](cad/README.md).

## Status

| Stage | What | State |
|---|---|---|
| 1. Data | Card index, art pre-dithering, slip renderer, per-MV count checks, PNG dry runs | **done** |
| 2. Bench print | ESC/POS driver (`momir print`, `print-test`); printer wired TTL direct to the Pi at 9600 baud | **done** (2026-11-21) |
| 3. Controls | KY-040 knob (turn / press / hold), TM1637 display (`momir run`, `--mock` without hardware); starts at boot via systemd | **done** (2026-11-21) |
| 4. Power | 9 V adapter → panel jack → printer; official USB-C supply → Pi 4 | **done** (bench) |
| 5. Hardening | Read-only root, fast boot, sync job | |
| 6. Enclosure | Print the designer's original body + lid (Printables 1735878); assemble | ready to print |

## Setup (PC)

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
```

## Build the card index

```bash
.venv/bin/momir build-data
```

This downloads Scryfall's `oracle_cards` bulk file (about 25 MB, cached in `data/cache/`). It then
filters the file to Momir-eligible creatures, writes `data/momir.db`, and runs the checks.
The filter keeps cards whose **front face** is a creature and that aren't `not_legal` in Vintage.
It drops tokens, art cards, planes and similar extras, meld results, and creatures that exist only
on a back face. It deliberately does **not** filter on `games`, because that field describes only
one printing. As of 2026-11-16 the pool is **18,145** creatures, and MV 14 and anything above 16
are empty.

`momir verify` checks the invariants (MV 13 is only Emrakul, MV 16 is only Draco, Palinchron is
present, Brisela is absent, …). It also compares per-MV counts with `snapshots/mv_counts.json`.
A count that drops, or grows by more than a set release could explain, fails the check. After a
new set release, look at the diff and accept it:

```bash
.venv/bin/momir verify --update-snapshot
```

## Art

```bash
.venv/bin/momir build-art --mv 7 8          # some mana values
.venv/bin/momir build-art --name "Draco"    # specific cards
.venv/bin/momir build-art                   # everything
```

This downloads Scryfall art crops to `data/cache/art_src/` (about 75 KB each, roughly 1.4 GB for
the whole pool). It then resizes them to 384 dots and applies gamma and Atkinson dithering,
writing 1-bit PNGs to `data/art/` (about 12 KB each, roughly 210 MB in total). Only `data/art/`
and `data/momir.db` go on the device. To re-tune without downloading again, use
`--redither --gamma 1.4`, or `--algorithm floyd-steinberg`.

## Dry-run slips

```bash
.venv/bin/momir roll 4 --scale 2            # random MV-4 creature -> data/samples/*.png
.venv/bin/momir render "Delver of Secrets"
.venv/bin/momir samples                     # edge cases: MV 0/13/14/16, DFC, flip, adventure, longest text
```

Each slip is 384 × 704 dots, which is 48 × 88 mm, a card's long edge. It shows the name and
cost, the art, the type line and rules text, and P/T. Transform and flip cards also get their
back face. The artist / ™ & © credit and "MOMIR TOKEN · MV n · 1 of N" go at the bottom.
If a card doesn't fit, the layout first drops reminder text, then shrinks the text, then drops
the art. Rules text is never cut.

## Tests

```bash
.venv/bin/pytest
```

The unit tests use synthetic cards. `tests/test_dataset.py` runs the invariant and snapshot
checks against the real `data/momir.db` once that file has been built.

## Data and image terms

Card data and images come from [Scryfall](https://scryfall.com/docs/api). Every request sends an
identifying User-Agent, and bulk files are cached. Card text and art are © Wizards of the Coast,
and art is © its artists, who are credited on every slip. This is a personal, non-commercial
project. Don't re-host the bulk data or the art.
