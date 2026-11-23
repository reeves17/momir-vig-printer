# How good are the MV 7, 8 and 9 creatures as Momir tokens?

Every creature at mana value 7, 8 and 9 in the box's pool (931 cards, both pools, as of
2026-11-22) was rated **bad**, **decent** or **good** as a Momir token. The anchor is the user's:
**a vanilla N/N at MV N is decent** (an 8/8 for 8). Ratings were done by Claude Sonnet subagents
in several rounds and checked for consistency.

## Results

*Note: these counts include the funny pool as it was before it was cut down to Un-sets and very silly cards later on 2026-11-22. The serious rows are unaffected.*

| MV | Pool | Bad | Decent | Good | Total |
|---|---|---|---|---|---|
| **7** | **both** | **188 (29%)** | **243 (38%)** | **212 (33%)** | **643** |
| 7 | serious | 182 | 234 | 205 | 621 |
| 7 | funny | 6 | 9 | 7 | 22 |
| **8** | **both** | **68 (31%)** | **78 (36%)** | **71 (33%)** | **217** |
| 8 | serious | 66 | 74 | 64 | 204 |
| 8 | funny | 2 | 4 | 7 | 13 |
| **9** | **both** | **26 (37%)** | **22 (31%)** | **23 (32%)** | **71** |
| 9 | serious | 26 | 20 | 22 | 68 |
| 9 | funny | 0 | 2 | 1 | 3 |

Each card's final rating and one-line reason are in
[mv-ratings-2026-11-22.json](mv-ratings-2026-11-22.json). Each entry also records how the rating
was decided:

- 565 cards: both passes agreed;
- 227 cards: tie-break;
- 139 cards: holistic check.

**Roughly a third land in each bucket at every MV.** MV 9 has the most bad rolls: 37% bad, and
all 26 of them are serious cards.

Examples:

- **Good:**
  - Agent of Treachery: steals their best permanent.
  - Etali, Primal Conqueror: exiles each all-land library, so the opponent decks out.
  - Hornet Queen, Ulamog's Crusher, Sphinx of the Steel Wind, Meteor Golem, Avenger of Zendikar.
  - Ghalta, Stampede Tyrant: 12/12 trample for 8.
  - Magmatic Force: 3 damage every upkeep.
- **Decent:** Duskdale Wurm (7/7 trample), Ancient Brontodon (vanilla 9/9 at 8), Tidal Kraken
  (6/6 unblockable at 8), Sphinx Sovereign (6/6 flier at 8).
- **Bad:**
  - Phage the Untouchable: a token isn't cast, so you lose.
  - Lord of the Pit and Liege of the Pit: sacrifice or take 7 every upkeep.
  - Naya Soulbeast, Cognivore and Inferno Project: 0/0 in Momir.
  - Plain small fliers such as Primoc Escapee (4/4 flier at 7) and Qumulox (5/4 flier at 8):
    worse than a vanilla N/N.

## How it was done

1. **Pass 1.** `scripts/mv_ratings.py export`. Eight Sonnet agents each rated one batch per MV
   (MV 7 in five batches, MV 8 in two, MV 9 in one), with the instructions in
   [mv-ratings-pass1-prompt.md](mv-ratings-pass1-prompt.md). Eight **calibration cards** were
   hidden in every batch to measure agreement between agents:
   - Duskdale Wurm, Phage the Untouchable, Avenger of Zendikar, Lord of the Pit;
   - Ancient Brontodon, Ulamog's Crusher, Sphinx of the Steel Wind, Inkwell Leviathan.

   **Finding:** clear cards were unanimous (Phage 8/8 bad, Crusher 8/8 good). Borderline cards
   were coin flips: Brontodon split 4 good / 4 decent, and Inkwell 5 / 3. One agent called a
   vanilla 6/6 at MV 7 "bad", another "decent".

2. **Tightened rubric and pass 2.** [mv-ratings-rubric.md](mv-ratings-rubric.md) adds explicit
   steps:
   - a **body band**: power + toughness within 2N ± 2 is decent;
   - **one level up** per significant ability, with two minor keywords counting as one;
   - **down** for drawbacks, and **straight to bad** for severe ones;
   - worked calibration answers.

   `scripts/mv_ratings.py pass2` re-shuffled all 931 cards into eight mixed-MV batches, again
   with hidden calibration cards. Fresh Sonnet agents rated them, each told to read the rubric
   and apply it to its batch.

   **Finding:** the borderline calibration cards became unanimous, 8/8 each. The two passes
   agreed on 69% of cards, and almost all disagreements were one level apart.

3. **Tie-break.** `scripts/mv_ratings.py tiebreak` collected the 281 disagreements, plus 26
   cards whose reasons depended on basic land types, since a pass-2 agent had wrongly assumed
   nobody controls Islands. Four Sonnet agents saw both earlier ratings and reasons and decided
   under the rubric plus its **Clarifications**:
   - both players control a mix of all five basic types;
   - significant abilities stack;
   - double strike is significant, and ward is minor;
   - check whether upkeep costs can actually be paid.

4. **Holistic check of small bodies.** Step-counting misjudged the 139 cards with a small printed
   body (power + toughness ≤ 2N − 6), in both directions. Plain small fliers came out "decent",
   and game-swinging effects like Agent of Treachery were capped at "decent".

   `scripts/mv_ratings.py holistic`. Two Sonnet agents re-rated them with a direct comparison
   ([mv-ratings-holistic.md](mv-ratings-holistic.md)): on a typical Momir board at X = N, would
   you rather have this card or a vanilla N/N?

   **Finding:** 77 of 139 changed. Most plain fliers went down to bad; removal and steal effects
   went up to good.

5. **Merge and spot-check.** `scripts/mv_ratings.py final DIR --out …` merges and tallies. A
   random sample of 24 final ratings was checked by hand. 22 were clearly right. 2 were
   borderline (Tidal Kraken and Sphinx Sovereign, both rated decent), and neither was a clear
   error.

The agents' raw outputs are in [mv-ratings-2026-11-22-raw/](mv-ratings-2026-11-22-raw/). The
script was checked against them: every batch file and the final ratings file are reproduced byte
for byte.

## Caveats

- **These are judgments, not simulations.** The disagreements show where reasonable players
  would differ, mostly between decent and good, and between decent and bad. Expect the
  boundaries to be fuzzy, and the totals to be good to within a few percent per bucket.
- **The context assumed is a typical mid-to-late Momir game:** both players have a few random
  tokens and roughly N lands of mixed basic types. A card can be better or worse on a particular
  board. Kederekt Leviathan is an example: it bounces everything, which is good when you're
  behind and bad when you're ahead.
- **The pool is the one on 2026-11-22.** New sets add cards; re-run to update.

## Re-running

1. Rebuild the card data. Then export the batches into a fresh folder:

   ```bash
   .venv/bin/python scripts/mv_ratings.py export data/mv-ratings --mv 7 8 9
   ```

2. Have Claude Code run each step with Sonnet subagents in the background, one per batch. Each
   agent gets these instructions and writes the file the next step reads:

   | Step | Instructions | Each agent writes |
   |---|---|---|
   | Pass 1 | [mv-ratings-pass1-prompt.md](mv-ratings-pass1-prompt.md) | `ratingsK.json` |
   | Pass 2 | [mv-ratings-rubric.md](mv-ratings-rubric.md) | `pass2/ratingsK.json`, with a `body` field |
   | Tie-break | the rubric including Clarifications, plus both earlier ratings | `tiebreakK_out.json` |
   | Holistic | the rubric's Momir rules plus [mv-ratings-holistic.md](mv-ratings-holistic.md) | `holisticK_out.json` |

3. Between those steps, run `pass2`, `tiebreak` and `holistic` in turn. At the end, run
   `final DIR --out docs/research/mv-ratings-YYYY-MM-DD.json`.
