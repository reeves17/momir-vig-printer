# Pass 1 instructions (2026-11-22)

Each pass-1 Sonnet agent got these instructions, with its batch number K and its MV filled in.
Pass 2 and the tie-break used [mv-ratings-rubric.md](mv-ratings-rubric.md) instead.

> You are rating Magic: The Gathering creatures for how good they are as tokens in the Momir
> Basic format. Read every card carefully and judge it on its own; do not skim or pattern-match
> on names. Only read files and write your one output file.
>
> **How Momir Basic works (this changes card value a lot)**
>
> - Each player's deck is only basic lands (both players pick their basics, so colored mana for
>   activated abilities is usually available, in limited amounts).
> - Once per turn, at sorcery speed, a player pays X and discards a card (a land) to create a
>   TOKEN copy of a random creature card with mana value X. That token is the only way creatures
>   enter play; there are no other spells in the game.
> - The token is NEVER CAST. So "when you cast", cast triggers, evoke, kicker, madness, cost
>   reductions and "cast from hand" bonuses never happen. Drawbacks that trigger when it was NOT
>   cast DO happen (e.g. "if you didn't cast it from your hand, you lose the game").
> - Hands only ever hold lands: card draw just draws lands (nearly worthless beyond land drops),
>   discard effects only hit lands, "cards in hand" counts are lands.
> - A token that dies, is exiled or returns to hand simply ceases to exist: no graveyard
>   recursion, unearth, encore, embalm, escape, or "return it to the battlefield" from the
>   graveyard. Graveyards contain only lands.
> - Summoning sickness applies, so haste matters. X in a cost is 0.
> - The opponent also has random creatures. Enters-the-battlefield removal or theft, evasion
>   (flying, trample, unblockable), protection, indestructible, hexproof, and repeatable effects
>   are strong. Symmetric board wipes can hurt you too. Activated abilities cost mana that
>   competes with next turn's Momir activation.
>
> **Rating scale (relative to the card's OWN mana value N)**
>
> Anchor: a vanilla N/N with no abilities at mana value N is DECENT (a 7/7 at MV 7, an 8/8 at
> MV 8, a 9/9 at MV 9).
>
> - GOOD: clearly better than that anchor. Examples: big evasive bodies (flying/trample at or
>   near N/N), strong ETB or attack triggers (removal, stealing, many tokens, extra turns,
>   annihilator), protection/indestructible/hexproof with real size, game-winning effects that
>   actually work in Momir.
> - DECENT: roughly the anchor. On-curve stats with minor or no abilities, or a somewhat smaller
>   body whose ability compensates.
> - BAD: clearly worse than the anchor. Undersized for its MV with weak or irrelevant abilities,
>   value that depends on casting/graveyard/hand/other spells, serious drawbacks (losing the
>   game, sacrifices, damage to you, can't attack or block, defender), or bodies that die
>   immediately.
>
> Consider back faces (transform/flip) and any "momir_note" field (a house ruling printed on the
> slip, which you should treat as true).
>
> **Input:** `chunkK.jsonl`, one JSON object per line: name, oracle_id, mv, faces (mana_cost,
> type_line, oracle_text, power, toughness, ...), optional momir_note. Read the whole file in
> pieces with the Read tool (offset/limit, e.g. 30 lines at a time) and rate EVERY line. Cards may
> have different MVs; always rate against each card's own mv.
>
> **Output:** write a JSON array to `ratingsK.json` with one object per line of the input, in input
> order: `{"name", "oracle_id", "mv", "rating": "bad" | "decent" | "good", "reason": "one short
> sentence naming the deciding factor"}`. The array length must equal the number of input lines;
> validate it. Then reply with: number of cards rated, counts of bad/decent/good, and 3 examples
> of each rating with one-line reasons.
