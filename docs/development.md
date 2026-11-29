# Development

How the card pool, the art and the slips are built, and how to work on the code. Everything here
runs on an ordinary computer; [pi-setup.md](pi-setup.md) covers the Raspberry Pi.

## Setup

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
```

Python 3.9 or newer. The extras are `[dev]` for pytest, `[pi]` for pyserial on the Pi, and
`[cad]` for the case remix scripts.

## Build the card index

```bash
.venv/bin/momir build-data
```

This downloads two Scryfall bulk files, cached in `data/cache/`:

- `oracle_cards` (about 26 MB): one entry per card, which the pool is built from;
- `default_cards` (about 81 MB): every printing, used to find each card's **original printing**.

It then filters the cards to Momir-eligible creatures, writes `data/momir.db`, and runs the checks.

**The filter** keeps cards whose **front face** is a creature and that aren't `not_legal` in
Vintage. It drops tokens, art cards, planes and similar extras, meld results, and creatures that
exist only on a back face. It deliberately does **not** filter on `games`, because that field
describes only one printing. The rules and the traps behind them are in
[research/build-guide.md](research/build-guide.md).

**Funny cards** form a separate pool: the Un-sets plus very silly cards.

- **Every Un-set creature:** Unglued, Unhinged, Unstable, Unsanctioned and Unfinity,
  silver-border and acorn cards included.
- **Very silly cards from other joke sets** (playtest cards, Mystery Booster, joke promos), but
  only those whose rules are a joke. These are the reviewed list in `momir/silly_keep.json`.
- **Left out:**
  - the plain or merely overpowered cards from those sets;
  - digital-only cards and previews of unreleased sets;
  - Unstable's augments, which can't exist alone;
  - Little Girl, whose mana value of ½ no X can match.
- **Regular cards a joke set reprinted,** like Steamflogger Boss, stay in the serious pool.

[funny-review.md](funny-review.md) covers how the list was chosen, and every card fix that
makes a funny card print sensibly (B.F.M., Common Curve Filler, …). Those fixes live in
`momir/fixes.py`.

`pool` in `momir.ini` picks what the box draws from: `both` (default), `serious` or `funny`.
Players can also switch while playing by turning the knob below 0.

**Sizes.** As of 2026-11-22 the pool has 18,550 entries: 18,076 serious and 474 funny. B.F.M.
counts once, and Common Curve Filler once at each MV 1–9. In the serious pool, MV 14 and
anything above 16 are empty.

**The original printing** is the earliest paper printing, with one exception for promos. A promo
from less than a year before the card's first real set (prerelease, Game Day, FNM, convention)
counts as a preview of that set, so the set is named. A card that came out as a promo long
before any set keeps the promo, e.g. Nalathni Dragon (Dragon Con, 1994).

**Checks.** `momir verify` checks the invariants and the card fixes. Examples: MV 13 is only
Emrakul, MV 16 is only Draco, Palinchron is present, Brisela is absent, and B.F.M. is one card.
It also compares per-MV counts with `snapshots/mv_counts.json`. A count that drops, or grows by
more than a set release could explain, fails the check. After a new set release, look at the
diff and accept it:

```bash
.venv/bin/momir verify --update-snapshot
```

## Art

```bash
.venv/bin/momir build-art --mv 7 8          # some mana values
.venv/bin/momir build-art --name "Draco"    # specific cards
.venv/bin/momir build-art                   # everything
```

This downloads Scryfall art crops to `data/cache/art_src/`: about 75 KB each, roughly 1.4 GB for
the whole pool. It then resizes them to 384 dots and applies gamma and Atkinson dithering. The
results are 1-bit PNGs in `data/art/`: about 12 KB each, roughly 210 MB in total. Only
`data/art/` and `data/momir.db` go on the device.

To re-tune without downloading again, use `--redither --gamma 1.4`, or
`--algorithm floyd-steinberg`. Playtest cards' crops include their card frame, so they're
trimmed to the drawing. After changing that trim, run `--trimmed --redither`.

## Dry-run slips

```bash
.venv/bin/momir roll 4 --scale 2            # random MV-4 creature -> data/samples/*.png
.venv/bin/momir render "Delver of Secrets"
.venv/bin/momir samples                     # edge cases: MV 0/13/14/16, DFC, flip, adventure, longest text
.venv/bin/momir run --mock                  # the whole box: keyboard knob, console display, PNG slips
```

**What a slip shows.** Each slip is 384 × 704 dots, which is 48 × 88 mm, a card's long edge.
It shows the name and cost, the art, the type line and rules text, and P/T. Transform and flip
cards also get their back face.

The footer has:

- the original printing ("First printed: Urza's Legacy (ULG) 1999 · Rare");
- the artist and ™ & © credit;
- "MOMIR TOKEN · MV n · 1 of N".

The art and artist come from Scryfall's chosen printing, usually the best scan, which may be a
later one.

**When a card is too long,** the layout first drops reminder text, then shrinks the text, then
drops the art. Rules text is never cut.

## Tests

```bash
.venv/bin/pytest
```

The unit tests use synthetic cards and need no data. `tests/test_dataset.py` runs the invariant
and snapshot checks against the real `data/momir.db`, and skips until that file has been built.
GitHub Actions runs the tests on every push.

## Code map

| Module | What it does |
|---|---|
| `momir/scryfall.py` | Polite Scryfall client: User-Agent, retries, bulk files |
| `momir/pool.py` | Which cards are in the pool, original printing, record format |
| `momir/fixes.py` | Card fixes, exclusions and the funny-pool filter |
| `momir/db.py` | SQLite card index, pools, uniform random roll |
| `momir/art.py` | Art download, trimming and dithering |
| `momir/render.py` | Slip layout and rendering |
| `momir/printer.py` | ESC/POS raster printing over serial |
| `momir/display.py`, `momir/controls.py` | TM1637 display and KY-040 knob |
| `momir/app.py` | The box's main loop: knob events, printing, pools |
| `momir/status.py` | The status slip |
| `momir/verify.py` | Dataset checks |
| `momir/cli.py` | The `momir` command |
| `scripts/` | The funny-card review export and the MV ratings pipeline |
| `deploy/` | Pi setup, read-only mode, updates and repair scripts |
