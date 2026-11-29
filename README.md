# Momir Vig printer

A small box for playing Magic: The Gathering's **Momir Basic** format at the table. Turn the knob
to a mana value and press it, and a thermal printer prints a random creature with that mana
value: your token, ready to put on the battlefield.

<p align="center">
  <img src="docs/images/slip-common-curve-filler.png" width="260" alt="A printed slip for Common Curve Filler, a 5/5 with a Momir note">
  &nbsp;&nbsp;
  <img src="docs/images/slip-status.png" width="260" alt="The box's status slip showing Wi-Fi, read-only mode and card counts">
</p>

The story of building it is on my blog:
[Building a Momir Basic printer](https://jakereeves.dev/posts/momir-basic-printer/). For a
step-by-step build with the parts list, a wiring diagram and photos, see
[How to build a Momir Basic printer](https://jakereeves.dev/posts/momir-basic-printer-build-guide/).

## What it does

- **Every creature card from the history of Magic,** about 18,000 of them, rolled uniformly at
  random for the chosen mana value (0–16).
- **Full slips:**
  - name, cost, dithered art, type line, full rules text and P/T;
  - back faces for transform and flip cards;
  - "First printed: set, year, rarity";
  - the artist credit.
- **Three pools,** switched by turning the knob below 0:
  - **serious:** tournament-legal cards;
  - **funny:** the Un-sets plus very silly joke cards;
  - **both** together.
- **Momir-aware.** Cards that don't make sense as a token get a short "Momir:" note. Examples
  are B.F.M., which spans two cards, and Common Curve Filler, whose number is picked at
  deckbuilding. See [the funny card review](docs/funny-review.md).
- **Built for a table, not a desk:**
  - a status slip for checking Wi-Fi and power without opening the case;
  - a read-only SD card, so it's safe to unplug at any time;
  - one-command updates from a computer.

## How it works

The card data is built on a computer from [Scryfall](https://scryfall.com/)'s bulk data. The art
is pre-dithered to 1-bit. Both are copied to a **Raspberry Pi 4**, which drives:

- a 58 mm TTL **thermal printer** (Maikrt MC206H) over its serial port;
- a **TM1637** six-digit display;
- a **KY-040** rotary encoder (the knob).

Everything fits in streamie_weenie's
[Momir Basic All-In-One MTG Printer](https://www.printables.com/model/1735878-momir-basic-all-in-one-mtg-printer)
case, with two wall plugs. Parts cost about $200 in November 2026.

## Build your own

The [build guide on my blog](https://jakereeves.dev/posts/momir-basic-printer-build-guide/)
walks through all of this in one place, with photos. The details live in this repo:

1. **Buy the parts:** [docs/hardware.md](docs/hardware.md) has the shopping list, with links
   and wiring.
2. **Print the case:** see [cad/README.md](cad/README.md).
3. **Set up the Pi:** [docs/pi-setup.md](docs/pi-setup.md) goes from a blank SD card to a
   working box in seven steps.
4. **If something goes wrong:** see [docs/troubleshooting.md](docs/troubleshooting.md).

## Try it without hardware

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
```

```bash
.venv/bin/momir build-data && .venv/bin/momir build-art
```

```bash
.venv/bin/momir run --mock
```

`--mock` uses the keyboard as the knob and the terminal as the display, and saves slips as PNGs
in `data/samples/printed/`.

The art download is about 1.4 GB. To skip it, run `momir build-data` only; slips then print
without art. More is in [docs/development.md](docs/development.md).

## Documentation

All docs are listed in [docs/README.md](docs/README.md). They include the hardware and setup
guides, troubleshooting, the development guide, and a build log of every change. They also
include research write-ups:

- how Momir printers are built;
- how good every MV 7–9 creature is as a token;
- how the funny pool was curated.

## Credits

- **Case:** [Momir Basic All-In-One MTG Printer](https://www.printables.com/model/1735878-momir-basic-all-in-one-mtg-printer)
  by **streamie_weenie** (CC BY-NC-SA 4.0).
- **Card data and images:** [Scryfall](https://scryfall.com/docs/api). Every request sends an
  identifying User-Agent, and bulk files are cached. This repo doesn't include card data or art;
  you download your own copy with `momir build-data`.
- **Development:** built with the help of [Claude Code](https://claude.com/claude-code). Some
  research steps used Claude subagents; their method, prompts and raw outputs are in
  [docs/research/](docs/research/).

## License

- **Code and docs:** [MIT](LICENSE).
- **Case remixes in [cad/](cad/):** [CC BY-NC-SA 4.0](cad/LICENSE), following the original
  model.

Momir Vig printer is unofficial Fan Content permitted under the
[Fan Content Policy](https://company.wizards.com/en/legal/fancontentpolicy). Not
approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the
Coast. ©Wizards of the Coast LLC. Card art is © its artists, who are credited on every slip.
