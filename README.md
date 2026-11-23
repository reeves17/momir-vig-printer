# Momir Vig printer

A device for Magic: The Gathering's **Momir Basic** format: choose a mana value, and it prints a
random creature card with that mana value on a 58 mm thermal printer, as the token you create.

Background research and the build plan are in
[reports/Momir Vig printer build guide.md](reports/Momir%20Vig%20printer%20build%20guide.md).
Setting up the Pi: [docs/pi-setup.md](docs/pi-setup.md); problems and fixes: [docs/troubleshooting.md](docs/troubleshooting.md); every change in order, with commands: [docs/build-log.md](docs/build-log.md). Research: how good MV 7–9 creatures are as Momir tokens, [docs/research/mv-ratings.md](docs/research/mv-ratings.md). The hardware plan (Pi 4 and printer in one box, two wall plugs) and the shopping list with
links and wiring are in [docs/hardware.md](docs/hardware.md). Case notes and remixes are in [cad/](cad/README.md).

## Status

| Stage | What | State |
|---|---|---|
| 1. Data | Card index, art pre-dithering, slip renderer, per-MV count checks, PNG dry runs | **done** |
| 2. Bench print | ESC/POS driver (`momir print`, `print-test`); printer wired TTL direct to the Pi at 9600 baud | **done** (2026-11-21) |
| 3. Controls | KY-040 knob (turn / press / hold), TM1637 display (`momir run`, `--mock` without hardware); starts at boot via systemd | **done** (2026-11-21) |
| 4. Power | 9 V adapter → panel jack → printer; official USB-C supply → Pi 4 | **done** (bench) |
| 5. Hardening | Read-only SD card (overlay file system), Wi-Fi power saving off, one-step updates (`deploy/update-pi.sh`) | **done** (2026-11-22) |
| 6. Enclosure | Print the designer's original body + lid (Printables 1735878); assemble | ready to print |

## Setup (PC)

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
```

## Build the card index

```bash
.venv/bin/momir build-data
```

This downloads two Scryfall bulk files, cached in `data/cache/`:

- `oracle_cards` (about 26 MB): one entry per card, which the pool is built from;
- `default_cards` (about 81 MB): every printing, used to find each card's **original printing**.

It then filters the cards to Momir-eligible creatures, writes `data/momir.db`, and runs the checks.
The filter keeps cards whose **front face** is a creature and that aren't `not_legal` in Vintage.
It drops tokens, art cards, planes and similar extras, meld results, and creatures that exist only
on a back face. It deliberately does **not** filter on `games`, because that field describes only
one printing.

**Funny cards are in, as a separate pool: the Un-sets plus very silly cards.**

- **Every Un-set creature:** Unglued, Unhinged, Unstable, Unsanctioned and Unfinity,
  silver-border and acorn cards included.
- **Very silly cards from everything else.** That means playtest sets, Mystery Booster and joke
  promos, but only those whose rules are a joke: a real booster pack or toy, a 30-minute timer,
  high-fives, puns that are the mechanic. They're the 136 on the reviewed list in
  `momir/silly_keep.json`.
- **Left out:** the plain or merely overpowered ones from those sets, like Maular, the Next
  Evolution. See [docs/funny-review.md](docs/funny-review.md).

They're flagged `funny_set`. Black-border Unfinity cards count as funny too; regular cards a
joke set reprinted, like Steamflogger Boss, don't. Digital-only cards and previews of unreleased
sets stay out, as do Unstable's augments (they can't exist alone) and Little Girl (mana value ½,
which no X matches). Text-only playtest cards with no illustration print without art. Funny cards
that printed wrong or made no sense were reviewed and fixed card by card; see
[docs/funny-review.md](docs/funny-review.md).

`pool` in `momir.ini` picks what the box draws from: `both` (default), `serious` (no funny cards)
or `funny` (only funny cards). You can also switch while playing by turning the knob below 0.

As of 2026-11-22 the pool is **18,550** entries: 18,076 serious and 474 funny (B.F.M. counts once,
Common Curve Filler once at each MV 1–9). In the serious
pool, MV 14 and anything above 16 are empty.

The original printing is the earliest paper printing, with one exception for promos. A promo from
less than a year before the card's first real set (prerelease, Game Day, FNM, convention) counts
as a preview of that set, so the set is named. A card that came out as a promo long before any set keeps the promo,
e.g. Nalathni Dragon (Dragon Con, 1994). Only 4 cards in the pool do.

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
back face. The footer has the original printing ("First printed: Urza's Legacy (ULG) 1999 ·
Rare"), the artist / ™ & © credit, and "MOMIR TOKEN · MV n · 1 of N". The art and artist come
from Scryfall's chosen printing (usually the best scan), which may be a later one.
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
