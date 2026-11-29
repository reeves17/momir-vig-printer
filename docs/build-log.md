# Build log

Everything done to build this box, in order, with the commit, the exact commands and where the
details live. To rebuild from scratch, follow [pi-setup.md](pi-setup.md); this log explains how
the project got to its current state and why. Problems and fixes are in
[troubleshooting.md](troubleshooting.md).

Conventions: Mac commands run in the repo root; the Pi is `pi@momir.local`. Work is committed
straight to `main` and pushed to GitHub (`reeves17/momir-vig-printer`).

## 2026-11-16: research, card data, hardware plan, Pi software

| Commit | What |
|---|---|
| `489ae04` | Research report ([research/build-guide.md](research/build-guide.md)) and stage 1: card index from Scryfall `oracle_cards`, art dithering, slip renderer, per-MV checks. |
| `66a9405` | Battery-powered case remix and parts list (kept as an alternative in [cad/README.md](../cad/README.md)). |
| `7baeeeb` | Switched to a plugged-in build: the designer's case, unchanged, with two wall plugs. |
| `c95e045` | Pi 4 1GB, with a shopping list of verified links ([hardware.md](hardware.md)). |
| `d9ba5ac` | Pi runtime: ESC/POS printer driver, TM1637 display, KY-040 knob, app loop, boot service, setup guide. |

On the Mac:

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
```

```bash
.venv/bin/momir build-data && .venv/bin/momir build-art
```

## 2026-11-21: hardware arrives; Pi brought up

Commit `a8b3716`.

- **Printer.** The printer was dead until a power-path fault was found with a multimeter. The
  unit is **TTL at 9600 baud**, not the RS232 the listing says, so it wires straight to Pi pin 8
  (TXD) and pin 6 (GND) ([troubleshooting.md](troubleshooting.md#printer-is-ttl-not-rs232)).
- **SD card.** Flashed with Raspberry Pi Imager 2.0.12: Pi OS Lite 64-bit (Debian 13 trixie),
  hostname `momir`, user `pi` with a password, home Wi-Fi, SSH on. `ssh-copy-id pi@momir.local`
  from the Mac.
- **Root setup.** `deploy/pi-root-setup.sh`, run by hand over `ssh -t` because `sudo` asks for the password:
  full UART on GPIO14/15, DejaVu font, password-free `systemctl poweroff`. Then the venv and
  `momir.ini` (pi-setup.md steps 2–3).
- **Bench test.** `momir print-test` and `momir print 3` printed; `display-test` showed
  `123456` in order; the knob worked.
- **Boot service.** Started at boot with `momir@pi.service` (pi-setup.md step 5).

## 2026-11-22: features, a Wi-Fi outage, read-only mode, funny card fixes

### First printing and funny pool modes (commit `f30fc7d`)

- **First printing.** Slips print "First printed: set (CODE) year · rarity", taken from
  Scryfall's `default_cards` (every printing). Real sets win over promos less than a year older;
  yearly promo series dated January 1st count from December 31st.
- **Funny pool.** Every creature that isn't Vintage-legal but has a released paper printing:
  Un-sets, Unknown Event and Mystery Booster playtest cards, joke promos.
- **Pool modes.** `pool = both | serious | funny` in `momir.ini`; turning the knob below MV 0
  cycles through them.

### Wi-Fi wiped by an unplug, then read-only mode (same commit)

- **The outage.** The Pi was unplugged without a shutdown while the case was assembled, which
  left `/etc/netplan/` with two empty files. Diagnosed through the router's live station list
  and fixed with `deploy/wifi-repair.sh` from the SD card in the Mac. The full write-up, with
  commands, is in [troubleshooting.md](troubleshooting.md#pi-boots-but-never-joins-wi-fi).
- **Read-only mode.** `deploy/pi-readonly-setup.sh`, run once by hand with sudo, turned on the
  overlay file system, plus the `momir-rw` helper for updates (pi-setup.md step 6).
- **Updates.** From then on, updates use `deploy/update-pi.sh`.

### Status slip (commit `2b612b4`)

- **Status slip.** Holding the knob on the pool screen, or `momir status --print`, prints
  Wi-Fi, address, clock sync, read-only mode, power, code and card data.
- **Update helper fix.** `momir-rw off` now reboots even when the remount is "busy". The fixed
  helper had to be installed once with sudo
  ([troubleshooting.md](troubleshooting.md#an-update-stops-at-mount-point-is-busy)).

### Funny card review and fixes (commit `ecff07b`)

The method, the triage rule, every fix and the reviewer instructions are in
[funny-review.md](funny-review.md). The exact sequence used:

1. **Export** all 897 funny cards with rendered slips into four chunks:

   ```bash
   .venv/bin/python scripts/funny_review_export.py data/funny-review 4
   ```

2. **Review.** In Claude Code, four `general-purpose` subagents ran in the background with
   `model: haiku`, one per chunk, each given the reviewer instructions from funny-review.md. Each
   wrote `findingsK.json`. Pooled, that was 256 flags, saved as
   [funny-review/findings-2026-11-22.json](funny-review/findings-2026-11-22.json).
3. **Triage.** Every "broken" flag and print problem was checked against `oracle_cards` before
   changing anything. Most flags were cards that are only weak as tokens; those were left alone.
4. **Code changes:**
   - general fixes in `render.py`, `pool.py` and `art.py`;
   - card fixes in `momir/fixes.py`;
   - database schema 3 (`art_id`, `art_trim`, `note`);
   - checks in `verify.py`;
   - tests in `tests/test_fixes.py`.
5. **Rebuild on the Mac.** `verify` reported MV 0 and MV 15 as having "shrunk". That's expected:
   Common Curve Filler and Awoken Nephilim left MV 0, and B.F.M.'s two halves became one card.
   So the snapshot was accepted:

   ```bash
   .venv/bin/momir build-data && .venv/bin/momir verify --update-snapshot
   ```

   ```bash
   .venv/bin/momir build-art --trimmed --redither && .venv/bin/momir build-art
   ```

   Then the fixed slips were rendered and looked at (B.F.M., Common Curve Filler, Loopy Lobster,
   Carnivorous Death-Parrot, Knight of the Widget, Kozilek, Wowzer, Awoken Nephilim).
6. **Deploy and print:**

   ```bash
   deploy/update-pi.sh
   ```

   ```bash
   ssh pi@momir.local 'cd momir-vig-printer && .venv/bin/momir print 15 --pool funny'
   ```

   B.F.M. printed in 19.7 s.
7. **Commit, push, deploy again** so the status slip's code version matches the commit.

Two follow-ups in the same session:

- **"Sent in 4201.7s".** The first B.F.M. print reported that because of a clock jump. `momir`
  now times prints with `time.monotonic` (troubleshooting.md).
- **B.F.M.'s art on an existing install.** It had to be fixed by hand: deleting the cached
  single-half file so `build-art` would join both halves. `build-art` now rejoins
  automatically when the joined file is missing or older than its halves
  (`test_build_art_recombines_over_an_old_single_half`). That manual step is no longer needed.

### Enolc, Perfect Clone (same day, caught on a read-through)

- **The miss.** The reviewers had flagged Enolc as broken, but triage filed it as a dud. With no
  commander, its cost and `*/*` are undefined, so its slip didn't make sense.
- **The fix.** A "Momir:" note in `momir/fixes.py`. The first version (commit `a3daff1`) made it
  a Clone: a copy of another creature you control, keeping its name. That turned out to be too
  strong. At MV 0, Momir costs no mana (just a discarded land), so it was a free copy
  of your best creature, far beyond any other MV 0 roll. The options were a Clone moved to MV 4,
  or an honest dud, and the dud was chosen. The note now reads "there are no commanders, so it
  copies nothing. It's a 0/0 and dies", and `verify` checks that it's still at MV 0 with its
  note.
- **The pool-wide scan.** Every funny card was scanned for undefined cost or stats. Only Enolc
  needed a fix; Shellephant, Catch of the Day, the die-roll cards and Loopy Lobster define their
  own stats.
- **So it can't recur,** `scripts/funny_review_export.py` now prints any such card without a
  fix. It printed 0 after the fix, and it does flag Enolc when its note is removed.

```bash
.venv/bin/momir build-data && .venv/bin/momir render "Enolc, Perfect Clone"
```

### B.F.M. note (same day)

- **Why.** The question came up of what happens when B.F.M. is rolled. As a token it's one 99/99 that
  can only be blocked by three or more creatures. Two of its sentences ("you must cast both
  B.F.M. cards…" and "sacrifice the other") are about the real two-card set, and do nothing
  for a token that isn't cast.
- **The odds at X = 15:** 1 in 5 in `both` (alongside Autochthon Wurm, Earthquake Dragon,
  Shadow of Mortality and Emrakul, the Aeons Torn), always in `funny`, never in `serious`.
- **The fix.** A note in `momir/fixes.py`: "this token is the whole B.F.M. It isn't cast, and
  there's no other card to sacrifice." `verify` now also checks that B.F.M. has its note.

```bash
.venv/bin/momir build-data && .venv/bin/momir render "B.F.M. (Big Furry Monster)"
```

### MV 7-9 card ratings (research, no code change to the box)

- **The ask.** Have Sonnet agents rate every creature at MV 7, 8 and 9 as
  bad, decent or good, anchored on "an 8 mana 8/8 is decent".
- **The rounds:**
  1. pass 1, eight agents;
  2. a tightened rubric and pass 2, eight agents;
  3. tie-breaks, four agents;
  4. a holistic check of small-bodied cards, two agents;
  5. a hand spot-check.
- **The results** are in [research/mv-ratings.md](research/mv-ratings.md), with the method,
  rubric, prompts and raw outputs. `scripts/mv_ratings.py` reproduces every batch and the final
  ratings file byte for byte.

### Doctor Strange, Master of Magic removed (same day)

- **Why.** Taken out of the funny pool as "not interesting": a 2/3 flier whose
  other abilities need cast spells.
- **How.** `momir/fixes.py` gained an `EXCLUDE` list, with a reason for each card. `momir
  verify` fails if an excluded card comes back. There's a test for it.
- **Rebuild.** MV 4 dropped from 4,116 to 4,115, so `verify` reported a shrink, which was
  accepted. The funny pool is now 903 and the total is 18,979.

```bash
.venv/bin/momir build-data && .venv/bin/momir verify --update-snapshot
```

### Funny pool: only Un-sets and very silly cards (same day)

- **Why.** The funny pool should be only Un-set cards and very silly cards; the playtest sets had plain or
  overpowered ones like Maular.
- **The classification.** Four Sonnet subagents classified the 565 funny cards without an Un-set
  printing as keep or drop. The keep list was then reviewed by hand, with four overrides.
- **The rule.** 136 cards are kept in `momir/silly_keep.json`. `fixes.funny_filter` keeps Un-set
  cards and the listed ones, using Un-set printings found in `default_cards`. Details are in
  [funny-review.md](funny-review.md).
- **Rebuild.** Every MV shrank by its dropped cards, as intended, and the snapshot was accepted.
  The funny pool went from 903 to 474 and the total to 18,550.
- **Checks.** `verify` now requires Dairy Cow, Five Kids in a Trenchcoat, Fruitcake Elemental and
  Noyd, and forbids Maular and Phyrexian Broodstar.

```bash
.venv/bin/momir build-data && .venv/bin/momir verify --update-snapshot
```

## 2026-11-29: public release

The repo was made public, so it was cleaned up for outside readers:

- **Private details removed.** Home Wi-Fi network names, the router model, the Pi's MAC address,
  home-network IP addresses and a time-zone hint were in the docs, a test and two scripts.
  They're replaced with generic examples (`HomeNet`, `192.168.1.50`), and the Wi-Fi repair
  report now lists the strongest networks instead of named ones. They were also in three older
  commits, so the history was rewritten with `git filter-repo --replace-text` and force-pushed.
  Commit IDs before this entry changed.
- **Docs reorganized:**
  - the README rewritten for visitors: what it is, how to build one, try it without hardware,
    credits, license;
  - the developer material moved to [development.md](development.md);
  - a docs index at [docs/README.md](README.md);
  - the research report and notes moved from `reports/` and `research_notes/` into
    [research/](research/);
  - wording that read like a chat log rewritten neutrally.
- **Licensing:** MIT for code and docs ([LICENSE](../LICENSE)), and CC BY-NC-SA 4.0 for the case
  remixes ([cad/LICENSE](../cad/LICENSE)), following the original model. The Wizards of the
  Coast Fan Content Policy notice is in the README.
- **Example slips** in `docs/images/` are rendered without card art (Scryfall asks that art not
  be re-hosted), and with placeholder network data.
- **CI.** GitHub Actions runs the tests on Python 3.10 and 3.13
  (`.github/workflows/tests.yml`); the dataset checks skip without a card index. The first run
  also tried 3.9, which the Ubuntu 26.04 runner no longer has; 3.9 is still tested locally.

## Updating the box (any time)

```bash
.venv/bin/pytest -q
```

```bash
git add -A && git commit && git push
```

```bash
deploy/update-pi.sh
```

Commit before deploying: the status slip's "Code" line reads the Pi's copy of `.git`. To check:

```bash
ssh pi@momir.local 'cd momir-vig-printer && .venv/bin/momir status'
```
