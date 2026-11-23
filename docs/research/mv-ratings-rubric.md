# Momir token rating rubric (v2)

Rate each creature as a TOKEN in Momir Basic: **bad**, **decent** or **good**, relative to its
own mana value N.

## How Momir Basic works (this changes card value a lot)

- Decks are only basic lands; both players pick their basics, so colored mana for activated
  abilities is usually available, in limited amounts.
- Once per turn, at sorcery speed, a player pays X and discards a card (a land) to create a token
  copy of a random creature card with mana value X. There are no other spells in the game.
- The token is NEVER CAST:
  - "when you cast", cast triggers, evoke, kicker, madness, cost reductions and "if you cast it"
    bonuses never happen;
  - "if you didn't cast it" drawbacks DO happen (Phage: you lose the game).
- Hands and libraries hold only lands:
  - card draw only draws lands (nearly worthless);
  - discard only hits lands;
  - "cards in hand" counts are lands;
  - "exile until a nonland card" exiles a whole library, so the opponent loses at their next
    draw (Etali, Primal Conqueror is a win).
- Graveyards hold only lands. A token that dies, is exiled or returns to hand just ceases to
  exist: no recursion, unearth, encore, embalm or escape. Counts of instants, sorceries or
  creature cards in graveyards are 0.
- Every creature on both sides is a token. Effects that only hit "nontoken" permanents do
  nothing, and effects on "creature tokens" hit everything.
- Summoning sickness applies, so haste matters. X in a cost is 0.
- Activated abilities cost mana that competes with next turn's Momir activation.

## Step 1: the body

Compare power + toughness with 2N (a vanilla N/N):

- **2N - 3 or less** → bad
- **2N - 2 to 2N + 2** → decent
- **2N + 3 or more** → good

Examples at MV 7 (2N = 14):

- **Decent:** 6/6 = 12, 7/7 = 14, 8/8 = 16.
- **Bad:** 5/5 = 10.
- **Good:** 9/9 = 18.

A 0/0 or other body that dies on entering is bad.

## Step 2: abilities move it one level

**Up one level** for each significant ability, but never above good:

- flying;
- shroud, hexproof, indestructible, or protection that matters;
- ETB or attack-trigger removal, steal or fight;
- annihilator;
- several extra bodies or a repeatable source of them;
- haste together with evasion;
- unblockable, or "can't be blocked except by…";
- a repeatable effect that swings the board.

**Two or more minor keywords count as one significant ability.** Minor keywords are trample,
vigilance, reach, first strike, menace, lifelink and deathtouch. A single minor keyword
doesn't move a card.

**Down one level** for a real drawback: an upkeep cost that's hard to pay, "can't block",
attacking only under a condition, damaging you, or a symmetric wipe that also hits you.

**Straight to bad** for a severe drawback:

- you lose the game;
- you must sacrifice your other creatures or take 7 or more damage each turn;
- defender on an undersized body;
- it dies on entering.

A "momir_note" field on a card is a house ruling printed on its slip; treat it as true.
Consider back faces (transform and flip).

## Calibration (apply the rubric exactly; these are the intended answers)

- **Duskdale Wurm, MV 7, 7/7 trample: decent.** 14 = 2N, and trample is one minor keyword.
- **Ancient Brontodon, MV 8, 9/9 vanilla: decent.** 18 is within 2N + 2.
- **Inkwell Leviathan, MV 9, 7/11 trample, islandwalk, shroud: good.** 18 = 2N (decent), and
  shroud is significant.
- **Ulamog's Crusher, MV 8, 8/8 annihilator 2: good.** Decent, then up one for annihilator.
- **Lord of the Pit, MV 7, 7/7 flying trample: bad.** Severe drawback: sacrifice a creature or
  take 7 every upkeep.
- **Phage the Untouchable: bad.** You lose the game.

## Clarifications (added for the tie-break round)

- **Basic lands.** Both players control a mix of all five basic land types, in roughly equal
  numbers and about N lands in total at MV N. None of them are snow. So "if you or the defending
  player controls an Island" is usually true.
- **Significant abilities stack.** Each one moves the card up a level separately, so two of
  them can take a bad body to good. Example: Avenger of Zendikar is a 5/5 at MV 7, so its body
  is bad. Its ETB makes about seven 0/1 plants and its landfall pumps them every land drop.
  Those are two significant abilities, so it's good.
- **Haste and flying** together count as one significant ability, not two.
- **Double strike** is significant. **Ward** is minor.
- **Upkeep or other costs:** check whether they can actually be paid in Momir before treating
  them as a drawback. For example, Herald of Leshrac's cumulative upkeep is "gain control of a
  land you don't control", which you can pay by taking the opponent's lands, so it's an upside.
