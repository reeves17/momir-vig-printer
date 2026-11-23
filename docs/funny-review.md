# Funny card review

The funny pool (Un-sets, playtest cards, joke promos) has cards that are printed across two
cards, refer to their own flavor text, or make choices during deckbuilding. Their slips need
checking, card by card. This page records how that was done on 2026-11-22, what was found,
what was fixed, and how to repeat it after a new joke set comes out.

## How it was done

1. **Export.** For each funny card, record what its slip prints, the full Scryfall data (flavor
   text, linked cards, watermark…) and a rendered slip:

   ```bash
   .venv/bin/python scripts/funny_review_export.py data/funny-review 4
   ```

   This writes `data/funny-review/chunk1-4.jsonl` and `slips/NNN.png`.

2. **Review.** Four Claude Haiku subagents ran in parallel, one per chunk. In Claude Code, ask
   for it like this: "run the funny card review in docs/funny-review.md with four haiku
   subagents, one per chunk". Each subagent is a `general-purpose` agent with `model: haiku`,
   running in the background, given the instructions below with its chunk number filled in. Each read every card,
   looked at the slip image of anything suspicious, and wrote a findings file. The instructions
   are under [Reviewer instructions](#reviewer-instructions) below. On 2026-11-22 they reviewed
   897 cards and flagged 256, 26 of them "broken". All findings are in
   [funny-review/findings-2026-11-22.json](funny-review/findings-2026-11-22.json).

3. **Triage.** Every "broken" flag and every print problem was checked against the real
   Scryfall data before anything changed. The rule used:

   - **Fix it** when the *slip* is wrong or leaves out something the card needs: text cut
     mid-sentence, missing stats, unresolved placeholders, flavor text the card makes you say,
     a frame baked into the art.
   - **Leave it** when the card is merely weak or inert as a token, because regular Momir works
     the same way: 0/0 X creatures die, "when you cast" never triggers, commander-only text does
     nothing.
   - **But a card whose cost or stats don't exist in Momir is never "just a dud".** Examples are
     stats that come from a commander or are chosen during deckbuilding. These always need a
     fix. Enolc, Perfect Clone was wrongly filed as a dud in the first triage, and the user
     caught it. `scripts/funny_review_export.py` now lists every such card that has no fix
     ("undefined cost or stats with no fix"), and that list must be empty. That covers Hydradoodle, Sawtooth Avenger, The Spike Cactus, Trapeze Artist,
     sticker, ticket, Attraction and Contraption cards, conjure, and Rulebreaker text.

## What was fixed

General fixes, for every card in both pools:

| Problem | Example | Fix | Where |
|---|---|---|---|
| Stats in parentheses deleted along with reminder text | Loopy Lobster's "Stage 1 — (1/4)" printed as "Stage 1 —" | Parentheses with no letters in them aren't reminder text and are kept | `render.REMINDER_RE` |
| Text refers to flavor text the slip didn't print | Carnivorous Death-Parrot: "sacrifice unless you say its flavor text" | The flavor text is printed when the rules mention it (8 cards) | `pool._flavor` |
| Text refers to a watermark, collector number or border | Knight of the Widget counts Order of the Widget watermarks | These are printed when the rules mention them | `pool.card_details` |
| Playtest "art" is the whole playtest card: name band, drawing, type bar | Kozilek, Compleated; Wowzer; Bolshack Dragon | The crop is trimmed to the drawing (`PLAYTEST_ART_TRIM`, ~470 cards; see below) | `pool.to_record`, `art.trim_image` |
| Phyrexian mana printed as "CP" | That Which Was Compleated | {C/P} prints as "CΦ", {G/P} as "GΦ" | `render._draw_symbol` |

Card fixes, in `momir/fixes.py`:

| Card | Problem | Fix |
|---|---|---|
| B.F.M. (Big Furry Monster) | One creature printed across two cards. Each half's text stops mid-sentence; the left half has no cost or P/T. | One slip: the full text, 15 black mana, 99/99, both halves of the painting side by side. A note says the token is the whole B.F.M., isn't cast, and has no other card to sacrifice, because those two sentences are about the real cards. Treating it as one creature is a house reading: read literally, each half is its own card, and the left half would be a 0/0. |
| Common Curve Filler | Its number is chosen during deckbuilding, so the slip was a MV 0 `*/*` | One card at each MV 1–9 with that number as cost and P/T |
| Awoken Nephilim | Copies a Guildpact Nephilim named during deckbuilding; was MV 0 `*/*` | Moved to MV 5 (every Guildpact Nephilim is MV 5), with a note to name one |
| Inspirational Antelope, Built Bear, Your Favorite Missing Character, The Strixhaven-Lorwyn Rover, Convention Maro | Choices made before the game (Maro's text has literal `[CHOICE A]`) | A "Momir:" note: make the choice when the token is created |
| The Faction Dragon | Cost comes from a commander faction; the slip had no cost | A note: no commander, so no faction and no cost |
| Enolc, Perfect Clone | A copy of your partner commander, so with no commander it had no cost and undefined `*/*`. Missed in the first triage. | A note: no commanders, so it copies nothing; it's a 0/0 and dies. It stays at MV 0 as a dud. A Clone reading was tried and rejected: at MV 0 it's a free copy of your best creature, far stronger than anything else there. |

## Only Un-sets and very silly cards (2026-11-22)

**The user's call:** "only unset cards and very silly cards". The rest of the funny pool had cards
that are just overpowered or plain, like Maular, the Next Evolution, a 10/10 Rulebreaker.

**How it was decided:**

1. All 565 funny cards without an Un-set printing were exported, with their rules text.
2. Four Claude Sonnet subagents classified each card as KEEP (very silly: the joke is in the
   rules) or DROP. They worked from a written definition with calibration cards.
   - **Keep:** Fruitcake Elemental, Stocking Tiger, Rarity, Bicycle Elemental.
   - **Drop:** Maular, Old Way Phyrexian, Panglacial Shinobi, Nira, Efteekay.
   - **Rule:** "when unsure, drop".
3. The full keep list (134) and the drops the agents named as borderline were reviewed by hand.
   Four calls were overridden:
   - **Chira, All In:** dropped. Its "gag" is only that it triggers a lot.
   - **Drake with Set's Mechanic:** dropped. Only the name is a joke, matching the agents' drop
     of Bear with Set's Mechanic.
   - **Colossal Dreadmaw and Storm Crow:** kept. It fuses two meme commons into one card.
   - **The Playful Winners:** kept. You put tally marks on the physical card.

**Result:**

- **Kept:** 136 cards, listed with their reasons in `momir/silly_keep.json`.
- **Dropped:** 429 cards.
- **The record:** every decision, with its reason and any override, is in
  [funny-review/silly-2026-11-22.json](funny-review/silly-2026-11-22.json).
- **Mechanism:** `fixes.funny_filter` keeps every card with an Un-set printing and every name
  on the list. Other funny cards leave both pools; regular cards are unaffected.
- **The funny pool went from 903 to 474**, and the whole pool to 18,550.
- **Some fixes now apply to cards that are gone:** Awoken Nephilim, Enolc, Convention Maro and
  others are out. Their notes stay in `fixes.py`, harmless, in case a card comes back.

**The definition given to the agents**, in short:

- **Keep:** the joke is in the rules. It breaks the fourth wall (real objects, people, speech,
  the physical card, events or Magic culture), has an absurd or parody premise, makes a pun
  into the mechanic, or is a deliberate joke template.
- **Drop:** it reads like a normal card (even if strong or odd), it's a design experiment, it's
  a Commander or deckbuilding variant, it's a crossover that plays straight, or it's mainly
  strong.

To add or remove a card, edit `momir/silly_keep.json` (name → reason) and rebuild.

**Removed from the pool** (the `EXCLUDE` list in `momir/fixes.py`, checked by `momir verify`):

| Card | Why |
|---|---|
| Doctor Strange, Master of Magic | 2026-11-22, the user's call: "not interesting". It's a 2/3 flier from Secret Lair Countdown whose other abilities need you to cast spells, which never happens in Momir. The regular Doctor Strange, Surgeon stays in the serious pool. |

`momir verify` checks that the B.F.M., Common Curve Filler, Awoken Nephilim and Enolc fixes are
still applied after every rebuild, and `tests/test_fixes.py` covers each fix.

**How the playtest trim was measured.** Playtest cards are marked `promo_types: ["playtest"]`
in Scryfall. All of their art crops are 626 × 457 pixels, with the drawing's box at the same
place in each. The box's border lines sit at about 7 % and 82 % of the height and 9 % and 91 %
of the width, so `PLAYTEST_ART_TRIM = "0.09,0.075,0.91,0.815"` keeps just the drawing. Checked
by eye on Experiment Five, Dairy Cow, Bolshack Dragon, Kozilek and Wowzer. Most Unknown Event
playtest cards have no artist and print without art anyway.

**B.F.M.'s art** is its two halves' crops joined side by side (`art.combine_side_by_side`).
`build-art` downloads both halves and rejoins them whenever the joined file is missing or older
than the halves, so installs from before the merge fix themselves.

## Repeating it

After a new set with funny cards:

1. Rebuild the data and art, then export (step 1 above). The export ends with "undefined cost
   or stats with no fix". Every card it lists needs a fix, whatever the reviewers say.
2. Run the review. Give each subagent one chunk and the instructions below, with that chunk's
   file and output paths.
3. Triage with the rule above, then add any card fixes to `momir/fixes.py`, with a test.
4. Rebuild: `momir build-data`, then `momir verify`. If a fix deliberately moves or merges
   cards, check the per-MV diff and accept it with `momir verify --update-snapshot`. Then run
   `momir build-art`, plus `momir build-art --trimmed --redither` if `PLAYTEST_ART_TRIM`
   changed.
5. Render the fixed cards (`momir render "Name"`) and look at them, run `pytest`, commit,
   push, and deploy with `deploy/update-pi.sh`. Finally, print one fixed card on the box.

## Reviewer instructions

Given to each subagent, with its chunk number filled in:

> You are reviewing "funny" Magic: The Gathering creature cards for a Momir printer. In Momir
> Basic a player pays X and gets a token copy of a random creature card with mana value X; the
> token is never cast and has no deckbuilding. The device prints the token as a 48 mm thermal
> slip showing only:
> - name, mana cost (symbols as letters in circles);
> - art, if the card has an artist;
> - type line, rules text, P/T; the back face for transform/flip cards;
> - a footer: first printing, artist credit, "MOMIR TOKEN · MV n · 1 of N".
>
> It doesn't show flavor text (unless the rules refer to it), the collector number, set symbol,
> watermark, border, frame or foil.
>
> Read every line of `chunkK.jsonl` in pieces. Each line has: `n`, `name`, `oracle_id`, `mv`,
> `first_printed`, `slip_prints` (what the slip prints), `scryfall` (full source data), and
> `slip_image`.
>
> Flag cards in these categories:
> - SPLIT_ACROSS_CARDS (combo pieces, text stopping mid-sentence);
> - OUT_OF_GAME_SETUP (deckbuilding or before-game choices, writing on the card, stickers put on
>   before play);
> - DEPENDS_ON_PHYSICAL_CARD (refers to art, flavor text, frame, border, collector number,
>   flipping or touching the card);
> - MISSING_INFO (missing cost or P/T, truncated text);
> - RENDER_PROBLEM (seen in the image: overlapping or cut text, wrong symbols, art showing card
>   text or frame);
> - OTHER.
>
> Don't flag cards that are silly but work as a token, '*' P/T defined by the text, X costs, or
> things that happen during play.
>
> Look at slip images only for suspected print problems (about 20 at most).
>
> Calibration: B.F.M. → SPLIT_ACROSS_CARDS, broken; Common Curve Filler → OUT_OF_GAME_SETUP,
> broken; Mesa Chicken → fine.
>
> Write a JSON array to `findingsK.json` of
> `{"n", "name", "oracle_id", "category", "severity": "broken"|"minor", "problem", "suggested_fix"}`,
> then report the count reviewed, flags by category, and the top 5.
