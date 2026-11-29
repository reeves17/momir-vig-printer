# Momir Basic and Related Random-Card Formats: Rules and Card-Pool Reference for a Paper Momir Printer

Research date: 2026-11-16. All Scryfall API counts were pulled live on 2026-11-16 between 11:55 and 12:05 local time. Card counts change with every new set, so a printer build should regenerate them from Scryfall bulk data rather than hard-coding them.

## Origin, avatar text, and how the format runs on MTGO and MTG Arena

### Takeaway
Momir Basic is 60 basic lands plus the Momir Vig, Simic Visionary Vanguard avatar. The avatar gives +0 hand (7 cards) and +4 life (24 life), and reads "{X}, Discard a card: Create a token that's a copy of a creature card with mana value X chosen at random. Activate only as a sorcery and only once each turn." MTGO still offers it as a Specialty queue format, though it was briefly pulled in April 2026. Arena runs it every few months as a free "Momir" Midweek Magic event. The Arena version uses an emblem, no life bonus, a 12-of-each-basic deck, and an Arena-only pool that includes some Momir-exclusive high-MV creatures.

### Cited Findings
**Avatar text and modifiers (current Oracle)**
- Momir Vig, Simic Visionary Avatar (set "pmoa", Magic Online Avatars). Oracle: "{X}, Discard a card: Create a token that's a copy of a creature card with mana value X chosen at random. Activate only as a sorcery and only once each turn." Hand modifier +0, life modifier +4 — [Scryfall API, named card](https://api.scryfall.com/cards/named?exact=Momir%20Vig,%20Simic%20Visionary%20Avatar); [Scryfall card page](https://scryfall.com/card/3831df29-83d4-48d6-a3d6-a5fbd5ddf30d)
- The older 2011 wording was "X, Discard a card: Put a token onto the battlefield that's a copy of a creature card with converted mana cost X chosen at random," also Hand +0 / Life +4. The mechanics are the same; only the templating changed — [CoolStuffInc, Robby Rothe, Jan 9 2011](https://www.coolstuffinc.com/a/mojhostos)
- In practice: 20 base life + 4 = 24 starting life, and the standard 7-card hand, since the modifier is +0 — [Wizards format page](https://magic.wizards.com/en/formats/momir-basic); [Scryfall API](https://api.scryfall.com/cards/named?exact=Momir%20Vig,%20Simic%20Visionary%20Avatar)

**Deck construction (MTGO)**
- Exactly 60 basic lands (Plains, Island, Swamp, Mountain, Forest) plus exactly 1 Momir Vig avatar. 2 players, about 10 minutes per game. Wizards' page says the format is on Magic Online and appears on Arena in "occasional variants" — [Wizards: Momir Basic](https://magic.wizards.com/en/formats/momir-basic)
- A 2012 MTGO guide adds: no snow basics, no dual lands, only the 60 basics, and no sideboard — [MTGO Library blog, Mar 25 2012](https://mtgolibrary.blogspot.com/2012/03/momir-basic-part-1.html) (summarized via search snippet)
- The 2006 primer explains why exactly 60 basics are required: extra lands would be unfair with cards like Arc-Slogger — [SCG, Jeff Till, "The Momir Basic Primer," June 14 2006](https://articles.starcitygames.com/articles/the-momir-basic-primer/)
- On MTGO the avatar was sold as the "Momir Basic Event Deck" (about $9.99–$10) under Special Sets in the store — [MTGGoldfish, Introduction to Momir Basic](https://www.mtggoldfish.com:443/articles/introduction-to-momir-basic); [Rhystic Studies, Feb 13 2026](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame) (Event Deck released November 2010)

**History timeline**
- Dissension released May 5, 2006. Vanguard players quickly found that a deck of 60 basics was the strongest build, and by late June 2006 Wizards officially recognized "Momir Basic" as an MTGO sub-format. Within months it had its own queues and daily events and became the default casual format, overtaking Singleton, Prismatic, Rainbow Stairwell and Vanguard — [MTG Salvation, "Momir Basic: 60% Luck, 40% Skill, 100% Awesome"](https://www.mtgsalvation.com/articles/15979-momir-basic-60-luck-40-skill-100-awesome); [PureMTGO, Chaos in the AEther](https://puremtgo.com/articles/chaos-aether); [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame)
- Rhystic Studies claims Momir Vig was one of five avatars in an "October 2005" Ravnica block rollout. That is doubtful, because Momir Vig the card is from Dissension (May 2006), and other sources tie the avatar to Dissension's MTGO release events. Treat the October 2005 date as unreliable — [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame) vs. [MTG Salvation](https://www.mtgsalvation.com/articles/15979-momir-basic-60-luck-40-skill-100-awesome)

**How MTGO builds the random pool**
- Momir picks from every creature in Magic's history, not from your library. The pool is the client's card database, which is why the format works digitally — [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame); [Wizards format page](https://magic.wizards.com/en/formats/momir-basic)
- I found no official Wizards document listing MTGO's exclusions. By construction, MTGO can only create cards that exist in the MTGO database. A Scryfall count of `t:creature game:mtgo` returns 17,578 creature cards, compared with 18,296 for the paper pool (paper `-is:funny -is:digital`), so roughly 700 paper-only creatures (mostly recent or paper-exclusive products) cannot appear on MTGO — [Scryfall search API](https://api.scryfall.com/cards/search?q=t%3Acreature+game%3Amtgo)

**MTGO status in 2026**
- An MTGO weekly announcement dated April 21, 2026 reportedly said Momir Basic was "temporarily removed" to fix functionality after the prior week's downtime, and would return when "SOS" launched. I saw this only in a search-result summary; the page itself did not render for me (JavaScript) — [MTGO Weekly Announcements, Apr 21 2026](https://www.mtgo.com/news/mtgo042126)
- MTGO runs Momir Basic as an on-demand two-player queue under the client's "Specialty" filter, not as a scheduled league — [MTGO Constructed Events](https://www.mtgo.com/en/MTGO/content/magic-online-constructed-events) (page is old, around 1,300 days)

**MTG Arena versions**
- Arena's "Momir Madness" debuted in September 2018 during the public beta. Vanguard avatars were not ported, so Momir became an emblem with no life modifier, and decks used 12 of each basic land — [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame)
- The emblem, "Factory of Momir Vig," reads: "{X}, Discard a Card: Create a token that's a copy of a random creature card with converted mana cost X," at sorcery speed, once per turn. Each player starts with 12 of each basic land type "to account for creature abilities" — [MTG Arena Zone, Momir's Madness Guide (Apr 7 2022)](https://mtgazone.com/momirs-madness-guide-and-strategy/)
- Arena players start at 20 life, not 24 — [search summary of MTG Arena Zone / mtg.wiki](https://mtgazone.com/momirs-madness-event-guide-and-strategy/)
- The Arena emblem draws from all creature cards on Arena, including Historic. To fill the high-MV curve, update 0.18.00.00 (Oct 2020) added Momir-only creatures that cannot be played in Constructed (Ulamog, the Ceaseless Hunger later entered Historic via Historic Anthology 3):
  - MV 8: Gigantomancer, Crash of Rhinos, Borborygmos Enraged, Bedlam Reveler, Tidespout Tyrant, Baleful Force, Griselbrand, Scaled Wurm, Hoverguard Sweepers
  - MV 9: Iona, Shield of Emeria; Blazing Archon; Demon of Death's Gate; Fire Dragon; Thing from the Deep; Furnace Dragon; Kuro, Pitlord; Colossus of Sardia
  - MV 10: Dragon Tyrant, Stratadon, Jin-Gitaxias, Core Augur, Dread Cacodemon, Ulamog, the Ceaseless Hunger
  - Source: [MTG Arena Zone, Momir's Madness Exclusive Cards (Oct 22 2020)](https://mtgazone.com/momirs-madness-exclusive-cards/). Note the article's own prose ("Impervious Greatwurm the only 10") describes the pool before the additions.
- A 2022 per-MV table of the Arena pool: MV1 181, MV2 523, MV3 559, MV4 441, MV5 296, MV6 136, MV7 64, MV8 15+9 exclusives, MV9 4+8, MV10 2+4, MV11 0, MV12 1 (Ghalta, Primal Hunger), MV13+ 0 — [MTG Arena Zone, 2022](https://mtgazone.com/momirs-madness-guide-and-strategy/)
- Arena variant "Momir Planeswalker" (War of the Spark Chronicles, May 2019): 12 of each basic plus one each of the 36 War of the Spark planeswalkers (96 cards). You can cast the walkers normally or discard to Momir, once per turn — [Hipsters of the Coast, May 25 2019](https://www.hipstersofthecoast.com/2019/05/guide-to-momir-planeswalker-on-mtg-arena/)
- 2026 Arena runs: a "Momir" Midweek Magic event ran April 14–16, 2026 and July 14–16, 2026 (BO1, free, unlimited entries; 1–2 wins earn a rare ICR, 3 wins earn a random cosmetic). Another is listed for December 15–16, 2026 — [MTG Arena Zone Momir guide (July 2026)](https://mtgazone.com/momir-midweek-magic-event-guide-6/); [Wizards Star Trek event schedule](https://magic.wizards.com/en/news/mtg-arena/star-trek-event-schedule); [Draftsim Arena calendar](https://draftsim.com/mtg-arena-schedule/)
- Wizards has rebalanced some Arena cards for Alchemy ("A-" prefix versions) — [mtg.wiki Rebalanced](https://mtg.wiki/page/Rebalanced). I found no source saying whether rebalanced versions or Alchemy cards are in the Momir emblem pool.

### Inferences
- For a paper printer that emulates MTGO: 24 life, 7-card hand, 60 basics, X + discard a card, sorcery speed, once per turn. The "discard a card" cost is any card, but in a 60-basic deck it is always a basic land.
- Arena's pool is much smaller and curated (Scryfall `game:arena` counts below), so a printer offering an "Arena mode" would need a custom list; Scryfall cannot reproduce the hidden Momir-exclusive cards.
- MTGO's exclusion rules are not documented. The safest emulation is "front face is a creature card that exists on MTGO, excluding tokens, Vanguard, Planes, and similar non-traditional cards."

### Gaps
- No official, current (2026) MTGO statement on whether Momir Basic returned after the April 2026 removal; the announcement text could not be fetched directly.
- No authoritative source on exactly which card categories MTGO's or Arena's randomizer excludes (e.g., whether Arena includes Alchemy or rebalanced cards, or whether MTGO includes meld back faces). The mtg.wiki Momir page (likely the best secondary source) returned HTTP 403, and mtg.fandom.com returned 402.
- Arena's 2026 Momir emblem wording (presumably now "mana value") was not confirmed.

## Paper adaptation: how the token works and common house rules

### Takeaway
The printed slip is a token that copies the card's printed (copiable) values: name, mana cost, color, types, rules text, P/T. It was never cast, so cast triggers, "if you cast it" conditions, and cast-based keywords do nothing, while ETB, death, and attack triggers work. When the token leaves the battlefield it ceases to exist, so bounce works as removal and reanimation fails. Discarding a land to pay is normal. No official multiplayer Momir rules exist; paper groups improvise, and paper "Momir cubes" often remove "whammy" cards like Phage.

### Cited Findings
- The avatar makes token copies; any token that leaves play is gone for good, so bounce works like removal. Death triggers work, but reanimation fails because tokens don't stay in the graveyard. Haunt and soulshift trigger but don't function. Tokens keep the original card's mana cost. The ability works once per turn no matter how many cards you draw — [SCG Momir Basic Primer, 2006](https://articles.starcitygames.com/articles/the-momir-basic-primer/)
- The same 2006 primer also says phased-out creatures never come back, and gives legend-rule advice (copy an opponent's legend to kill it). Both reflect 2006 rules and are outdated (see Inferences) — [SCG primer](https://articles.starcitygames.com/articles/the-momir-basic-primer/)
- Cards that check casting fail in Momir. Example: Furnace Dragon's ability "won't trigger because it wasn't cast from hand" — [MTG Arena Zone exclusive cards](https://mtgazone.com/momirs-madness-exclusive-cards/)
- Game-losing or self-destructive hits:
  - Phage the Untouchable (MV7): loses the game when it enters without being cast from hand — [SCG primer](https://articles.starcitygames.com/articles/the-momir-basic-primer/); [MTG Arena Zone 2026](https://mtgazone.com/momir-midweek-magic-event-guide-6/)
  - Demonlord Belzenlok (MV6): with an all-land library, exiles your whole library and decks you — [MTG Arena Zone 2022](https://mtgazone.com/momirs-madness-guide-and-strategy/); [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame)
  - Genesis Hydra enters with zero counters (X=0) and dies — [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame)
  - Dungrove Elder dies with no Forests in play — [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame)
  - Ancestral Statue bounces one of your nonland permanents, which kills your tokens — [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame)
  - Creature cards with "you lose the game" in their text (paper pool): Archfiend of the Dross (MV4), Enduring Angel // Angelic Enforcer (MV5), Phage the Untouchable (MV7) — [Scryfall: t:creature o:"you lose the game"](https://api.scryfall.com/cards/search?q=t%3Acreature+-is%3Afunny+-is%3Adigital+game%3Apaper+o%3A%22you+lose+the+game%22)
- Transforming double-faced cards: since March of the Machine introduced transforming double-faced tokens (Incubators), a token copy of a transforming DFC is itself a transforming double-faced token and can transform. MDFC copies cannot transform. Sources are community rules sites quoting CR 707.8a, not an official Wizards page — [mtg.wiki Transform](https://mtg.wiki/page/Transform); [r/mtgrules, Dec 2024](https://pol1.lr.ggtyler.dev/r/mtgrules/comments/1hmyj3f/creating_token_copies_of_transforming_cards); [tappedout: Can copies of cards transform?](https://tappedout.net/mtg-questions/can-copies-of-cards-transform)
- Paper history:
  - March 13, 2012: the first filmed paper version, a "Momir Basic Cube" by the In Contention Podcast — [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame)
  - Kranny's 615-card portable Momir cube allowed two activations per turn and excluded "whammy" cards like Phage — [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame); [CoolStuffInc, Momir Basic Cube, Apr 2012](https://www.coolstuffinc.com/a/mattkranstuber-042012-momir-basic-cube)
  - 2023: a Reddit user assembled a 13,531-creature paper collection (Alpha through March of the Machine: The Aftermath) — [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame)
- Existing thermal-printer builds: VolrathsShapeshifter (Raspberry Pi + Python) and Toxygene (receipt-style card with a low-res scan). The web "Momir Basic Tool Kit" emulates the ability with Paper/Arena/MTGO pool filters, and its author suggests pairing it with Infinitokens for paper — [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame)
- Other paper approaches: some players use a receipt printer, others dry-erase cards with creatures written out by hand — [hamatti notes](https://notes.hamatti.org/Gaming/Board-games/Magic-the-Gathering---Momir-Basic) (via search snippet)
- Multiplayer: I found no published rules set for multiplayer, 2HG, or Commander Momir. A StarCityGames article mentions a request for "Two-Headed Giant Momir/Jhoira Basic," but its text was not retrieved — [SCG](https://articles.starcitygames.com/?p=21601). Under official 2HG rules, teams share a life total — [Wizards 2HG format page](https://magic.wizards.com/en/content/two-headed-giant-format)
- Thermal receipt paper usually contains BPA, which matters if players handle slips heavily — [Hackaday, Dec 24 2022](https://hackaday.com/2022/12/24/a-dungeon-master-with-a-thermal-printer/)

### Inferences
- Printer content: print the full Oracle text, mana cost (so MV and color are clear), type line, and P/T. For transforming DFCs, print both faces, since the token can transform under current rules. For MDFCs, adventures, and prototype cards, print only the creature face. For prototype cards, use the full (non-prototype) characteristics, because the token isn't cast prototyped. For flip (Kamigawa) cards, print both halves, since the copy can flip.
- Cast-dependent cards to annotate or optionally exclude: cards with "when you cast" triggers (Eldrazi titans' cast triggers, e.g., Emrakul, the Aeons Torn's extra turn), cascade, evoke/dash/blitz/prototype alternate costs, Phage, and X-cost creatures that enter with X counters (they enter with X=0).
- Rules points where the 2006 primer is outdated. I did not fetch the current Comprehensive Rules to cite these, so verify before printing in a rules insert:
  - Since 2013 (M14), the legend rule applies per controller, so copying an opponent's legend no longer kills it.
  - Current phasing rules let phased-out tokens phase back in.
- Reasonable house-rule menu, inferred from the variants above:
  - MTGO standard: 24 life, once per turn, sorcery speed.
  - Arena-style: 20 life.
  - Multiplayer free-for-all: 24 life each, each player activates once on their own turn.
  - 2HG: shared team life; whether it is 30 or 48 is a house choice, as no source sets one.
  - "Cube mode": two activations per turn, as in Kranny's cube.
  - "No whammies" toggle: exclude Phage, Belzenlok, and similar cards.
  - Re-roll on a printed MV with zero creatures. On MTGO, activating at an empty MV such as 14 presumably creates nothing, but I found no source confirming this.

### Gaps
- No source documenting specific community house rules for multiplayer Momir life totals, 2HG, or "Momir EDH"; these are unstandardized.
- No official ruling-level source was retrieved for the DFC token-copy rule (CR 707.8a), the per-controller legend rule, or phasing of tokens; verify against the current Comprehensive Rules.

## Card pool: what to include or exclude, and notable hits by mana value

### Takeaway
A paper-faithful pool is "traditional, non-funny, non-digital cards whose front face is a creature," using Scryfall's `t:creature -is:funny -is:digital game:paper` minus non-creature-front transforming DFCs and meld results. Scryfall's default search already excludes tokens, emblems, Vanguard, Planes, Schemes, and art cards, and `-is:funny` removes Un-set (silver-border and acorn) and Playtest cards. Universes Beyond (about 2,700 creatures) and the two ante creatures are optional toggles. At the top end the pool is tiny: MV 13 is only Emrakul, the Promised End, MV 14 is empty, MV 15 has 4 cards, and MV 16 is only Draco.

### Cited Findings
**What Scryfall's query does and doesn't catch**
- `t:creature` matches any face, so the paper query includes transforming DFCs whose front face is not a creature. 77 such cards are in the 2026-11-16 paper result, by MV: 0→2, 1→5, 2→23, 3→17, 4→15, 5→9, 6→5, 7→1. Examples: Westvale Abbey // Ormendahl (land front, MV 0), Hostile Hostel // Creeping Inn (land front, MV 0), Altar of the Wretched (artifact front), Kamigawa sagas such as Boseiju Reaches Skyward // Branch of Boseiju — [Scryfall search API, multi-face analysis](https://api.scryfall.com/cards/search?q=t%3Acreature+-is%3Afunny+-is%3Adigital+game%3Apaper+%28is%3Atransform+OR+is%3Amdfc+OR+is%3Ameld+OR+is%3Aflip+OR+is%3Asplit+OR+is%3Aadventure%29)
- Scryfall lists meld results as their own cards with a mana value, so they land in `mv=N` counts. Meld-result creatures in the paper result: Hanweir, the Writhing Township (MV3), Titania, Gaea Incarnate (MV3), Chittering Host (MV7), Mishra, Lost to Phyrexia (MV7), Ragnarok, Divine Deliverance (MV7), Brisela, Voice of Nightmares (MV11). (Urza, Planeswalker is a non-creature meld result.) These are back faces and should be excluded — [Scryfall: is:meld](https://api.scryfall.com/cards/search?q=is%3Ameld+-is%3Afunny)
- Multi-face layout breakdown among paper creature matches: transform 323, adventure 131, MDFC 50, flip 20, prototype 19, meld 17 (parts and results). No split cards with a creature half appeared — [Scryfall search API](https://api.scryfall.com/cards/search?q=t%3Acreature+-is%3Afunny+-is%3Adigital+game%3Apaper+%28is%3Atransform+OR+is%3Amdfc+OR+is%3Ameld+OR+is%3Aflip+OR+is%3Asplit+OR+is%3Aadventure%29)
- Ante creatures (paper, non-funny): exactly two, Tempest Efreet (MV4) and Timmerian Fiends (MV3) — [Scryfall: t:creature o:/\bante\b/](https://api.scryfall.com/cards/search?q=t%3Acreature+o%3A%2F%5Cbante%5Cb%2F+-is%3Afunny)
- Universes Beyond creatures in the paper pool: 2,707 — [Scryfall: is:universesbeyond](https://api.scryfall.com/cards/search?q=t%3Acreature+-is%3Afunny+-is%3Adigital+game%3Apaper+is%3Auniversesbeyond)
- Excluded by the filters:
  - `is:funny` creatures (Un-sets, silver-border, acorn, Playtest): 745 — [Scryfall: t:creature is:funny](https://api.scryfall.com/cards/search?q=t%3Acreature+is%3Afunny)
  - `is:digital` creatures (Alchemy, MTGO/Arena-only): 3,916 — [Scryfall: t:creature is:digital](https://api.scryfall.com/cards/search?q=t%3Acreature+is%3Adigital)
- Tokens are not in default Scryfall results; they only appear with an explicit layout or extras query (verified: `layout:token` returns token cards that the base query did not) — [Scryfall search API](https://api.scryfall.com/cards/search?q=t%3Acreature+-is%3Afunny+-is%3Adigital+game%3Apaper+layout%3Atoken)

**Top-end creatures (paper pool, MV ≥ 12, 2026-11-16)** — [Scryfall: t:creature mv>=12](https://api.scryfall.com/cards/search?q=t%3Acreature+mv%3E%3D12+-is%3Afunny+-is%3Adigital+game%3Apaper)
- MV 12 (11 cards): Blightsteel Colossus, Emrakul, the World Anew, Ghalta, Primal Hunger, Hierophant Bio-Titan, Icebreaker Kraken, Iname as One, It That Betrays, Lumbering Megasloth, Nyxborn Behemoth, Scion of Draco, Thrasta, Tempest's Roar
- MV 13 (1): Emrakul, the Promised End
- MV 14 (0): none
- MV 15 (4): Autochthon Wurm, Earthquake Dragon, Emrakul, the Aeons Torn, Shadow of Mortality
- MV 16 (1): Draco
- MV 17+: none

**MV 0 creatures (paper pool, 23 matches; 21 after removing the two land-front DFCs)** — [Scryfall: t:creature mv=0](https://api.scryfall.com/cards/search?q=t%3Acreature+mv%3D0+-is%3Afunny+-is%3Adigital+game%3Apaper)
- Asmoranomardicadaistinaculdacar, Chamber Sentry, Crimson Kobolds, Crookshank Kobolds, Cryptic Trilobite, Dryad Arbor, Endless One, Hangarback Walker, Kobolds of Kher Keep, Marketback Walker, Memnite, Omarthis, Ghostfire Initiate, Ornithopter, Phyrexian Marauder, Phyrexian Walker, Rograkh, Son of Rohgahh, Shield Sphere, Shifting Wall, Stonecoil Serpent, Ugin's Conjurant, Walking Ballista
- Excluded: Westvale Abbey // Ormendahl and Hostile Hostel // Creeping Inn (land fronts)
- Several of these are X-cost or "enters with counters" cards that enter as 0/0 and die (Endless One, Hangarback Walker, Walking Ballista, Stonecoil Serpent, Chamber Sentry, Shifting Wall, Phyrexian Marauder, Ugin's Conjurant, Cryptic Trilobite, Marketback Walker). This follows from their Oracle text and the token not being cast; inference, not separately sourced.

**Notable hits cited by strategy writers**
- MV 7: best are Ancient Ooze, Angel of Despair, Platinum Angel, Serra Avatar, Shauku, Endbringer; worst are Lunar Avenger, Phage, Solarion (0/0), Sutured Ghoul (0/0) — [SCG primer 2006](https://articles.starcitygames.com/articles/the-momir-basic-primer/)
- MV 8: best are Akroma, Angel of Wrath, Sundering Titan, Vampiric Dragon; worst are Cognivore (0/0), Scornful Egotist — [SCG primer](https://articles.starcitygames.com/articles/the-momir-basic-primer/)
- MV 9: best are Blazing Archon, Bringer of the Red Dawn, Kuro, Pitlord; worst are Chromescale Drake, Grozoth, Suncrusher — [SCG primer](https://articles.starcitygames.com/articles/the-momir-basic-primer/)
- MV 10: Broodstar, "the most expensive 0/0 ever" — [SCG primer](https://articles.starcitygames.com/articles/the-momir-basic-primer/)
- Arena: Platinum Angel and Agent of Treachery at 7; Hoverguard Sweepers at 8; Blazing Archon or Zacama at 9; Ulamog, the Ceaseless Hunger, Jin-Gitaxias, or Impervious Greatwurm at 10. Platinum Angel and Sundering Titan can force concessions — [MTG Arena Zone 2022](https://mtgazone.com/momirs-madness-guide-and-strategy/); [MTG Arena Zone 2026](https://mtgazone.com/momir-midweek-magic-event-guide-6/)
- Landwalk is stronger than usual. Swampwalk is the most common; only four creatures have plainswalk. Man-o'-War-style and Ravenous Chupacabra-style ETB creatures and Dinrova Horror are strong; morphs and Hydroid Krasis are weak — [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame)

### Inferences
- Recommended default pool: front face has type Creature; not a meld result; not funny or acorn; not digital-only; available in paper. Optional toggles: Universes Beyond (2,707), ante (2), "no whammies" (Phage, Demonlord Belzenlok, Archfiend of the Dross, etc.), "MTGO-only" pool (`game:mtgo`), and an approximate "Arena" pool (`game:arena`).
- Split cards: in the current paper pool, no split card has a creature half, so this is moot. Kamigawa flip cards (front is a creature) and adventure creatures (MV is the creature half's MV) belong in the pool.
- "Licids" (creatures that become Auras) are ordinary creature cards and belong in the pool; they work normally as tokens. They are not excluded by any source I found.
- Universes Beyond: MTGO and Arena include whichever UB sets they carry. For "paper Momir," including UB is a taste call. Wizards treats UB cards as normal Magic cards.
- Because the top MVs have so few cards, the printer's high-X results are nearly fixed: X=13 always gives Emrakul, the Promised End, and X=16 always gives Draco. With current printings, both are effectively unreachable or useless without ramp. The printer should handle X=14 and X≥17 by printing "no creature" rather than crashing.

### Gaps
- I couldn't confirm whether MTGO or Arena exclude meld results, cast-reliant cards, or Alchemy rebalanced versions from their randomizers.
- I didn't break out how many Universes Beyond creatures fall at each MV.
- The 77 non-creature-front DFC exclusions and 6 meld-result exclusions were computed from Scryfall data by my own script (front-face `type_line` check), not taken from a published source.

## Unique creature cards per mana value (Scryfall counts) and activation strategy

### Takeaway
As of 2026-11-16, the paper pool (`t:creature mv=N -is:funny -is:digital game:paper`) totals 18,296 matches, or 18,213 after removing non-creature-front DFCs and meld results. The curve peaks at MV 3 (about 4,550) and thins sharply after MV 7: 8→207, 9→68, 10→36, 11→11, 12→11, 13→1, 14→0, 15→4, 16→1. Strategy writers agree on a few points: play MV 2 early, consider skipping MV 1 and often MV 3, and aim to hold out for 7–8. Their preferred top-end targets differ with the pool size of each era.

### Cited Findings
**Paper and MTGO counts by MV (queried 2026-11-16, ~11:55–12:00 local time)**

Query templates:
- Paper: `t:creature mv=N -is:funny -is:digital game:paper`
- MTGO: `t:creature mv=N game:mtgo`
- Arena: `t:creature mv=N game:arena`

Each count is the API `total_cards` from `https://api.scryfall.com/cards/search?q=...`. Scryfall's default `unique=cards` mode counts one entry per Oracle card.

| MV | Paper (raw) | Paper (adjusted, see note) | MTGO (raw) | Arena (Scryfall raw) |
|---|---|---|---|---|
| 0 | 23 | 21 | 23 | 8 |
| 1 | 1,228 | 1,223 | 1,169 | 664 |
| 2 | 3,613 | 3,590 | 3,501 | 2,258 |
| 3 | 4,570 | 4,551 | 4,374 | 2,427 |
| 4 | 3,955 | 3,940 | 3,769 | 1,825 |
| 5 | 2,577 | 2,568 | 2,480 | 1,151 |
| 6 | 1,362 | 1,357 | 1,325 | 576 |
| 7 | 628 | 624 | 602 | 250 |
| 8 | 207 | 207 | 203 | 81 |
| 9 | 68 | 68 | 67 | 41 |
| 10 | 36 | 36 | 36 | 18 |
| 11 | 12 | 11 | 12 | 6 |
| 12 | 11 | 11 | 11 | 3 |
| 13 | 1 | 1 | 1 | (not queried) |
| 14 | 0 | 0 | 0 | (not queried) |
| 15 | 4 | 4 | 4 | (not queried) |
| 16 | 1 | 1 | 1 | (not queried) |
| Total | 18,296 | 18,213 | 17,578 | 9,312 (all MVs) |

- Sources: [Scryfall API, paper example mv=8](https://api.scryfall.com/cards/search?q=t%3Acreature+mv%3D8+-is%3Afunny+-is%3Adigital+game%3Apaper); [Scryfall API, MTGO total](https://api.scryfall.com/cards/search?q=t%3Acreature+game%3Amtgo); [Scryfall API, Arena total](https://api.scryfall.com/cards/search?q=t%3Acreature+game%3Aarena). The per-MV queries follow the same pattern. The raw paper sum across MV 0–16 equals the 18,296 total, which confirms that no paper creature has MV ≥ 17.
- "Adjusted" removes the 77 transforming DFCs with non-creature fronts and the 6 meld-result creatures listed in the previous section. Same Scryfall data, my computation.
- The MTGO and Arena columns are not adjusted. They include digital-only cards, and the Arena column likely includes Alchemy and rebalanced cards, so it overstates the actual Momir emblem pool. The 2022 Arena Zone table (MV1 181 … MV7 64, MV8 15+9) shows a much smaller curated pool — [MTG Arena Zone 2022](https://mtgazone.com/momirs-madness-guide-and-strategy/)
- For comparison over time: the 2005/2006 MTGO pool had only 98 viable 7-drops, versus 624 in paper today — [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame). At Arena launch (2018), Zacama was the only 9 and Impervious Greatwurm the only 10 — [MTG Arena Zone, 2020](https://mtgazone.com/momirs-madness-exclusive-cards/)

**Activation strategy (by era)**
- 2006 (MTGO, small pool): MV 9 was the "most effective creature generation" level, and 11 was the best for giants (Darksteel Colossus etc.) but costs two skipped turns. MV 10 was generally a waste. MV 8 gives the best odds for direct damage and removal; MV 9 for fliers and haste. On the draw, play a 2-drop and skip the 3-drop — [SCG primer, 2006](https://articles.starcitygames.com/articles/the-momir-basic-primer/)
- 2011 (MoJhoSto context): activate Momir at 0, 1, 2, 4 and so on, avoid paying 3, and avoid 13, 14, and 16 — [CoolStuffInc 2011](https://www.coolstuffinc.com/a/mojhostos)
- 2022 (Arena): going first is better; consider skipping 1-drops; aim for 7 or 8, treat 9 as risky, and treat 10 as the usual hard stop. Activate before combat — [MTG Arena Zone 2022](https://mtgazone.com/momirs-madness-guide-and-strategy/)
- 2026 (Arena): aim for 8 and keep making creatures. Without ramp, start activating on turn 3 on the play or turn 2 on the draw — [MTG Arena Zone 2026](https://mtgazone.com/momir-midweek-magic-event-guide-6/)
- 2026 general: the common goal is reaching 8-drops like Hoverguard Sweepers. Skip turn 1 on the play but never skip turn 2; never mulligan — [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame)

### Inferences
- With today's paper pool, the 8→9→10 tiers are now thin (207/68/36), so variance at 9–10 is high. MV 11–12 are almost fully knowable: 11 cards each. At MV 12, about a third of the cards are game-winning (Blightsteel Colossus, Emrakul, the World Anew, It That Betrays, Ghalta, Thrasta).
- The printer UI could show the live count per MV so players can make informed choices.

### Gaps
- Per-MV counts for Universes Beyond only, and for "MTGO-adjusted" or "Arena-adjusted" pools, were not computed.
- Arena per-MV counts for MV 13–16 were not queried (likely 0 or near 0, except possibly Arena-exclusive cards that Scryfall doesn't index).

## Related variants a printer might support

### Takeaway
The main relative is MoJhoSto, which adds the Jhoira of the Ghitu avatar (random instants or sorceries) and the Stonehewer Giant avatar (random Equipment) to Momir. Both texts are on Scryfall, so a printer could support them with "instant," "sorcery," and "equipment" pools. Other Arena variants (Momir Planeswalker, Oko's Madness) and paper "Momir cubes" exist. I found no documentation of "Momir Pauper," "Momir EDH," Prismatic-Momir, or Planechase-Momir hybrids.

### Cited Findings
- Jhoira of the Ghitu Avatar: Hand +1, Life +0 — [Scryfall API](https://api.scryfall.com/cards/named?exact=Jhoira%20of%20the%20Ghitu%20Avatar). Current Oracle:
  - "{3}, Discard a card: Copy three instant cards chosen at random. You may cast one of the copies without paying its mana cost."
  - "{3}, Discard a card: Copy three sorcery cards chosen at random. You may cast one of the copies without paying its mana cost. Activate only as a sorcery."
- Stonehewer Giant Avatar: Hand +1, Life −5 — [Scryfall API](https://api.scryfall.com/cards/named?exact=Stonehewer%20Giant%20Avatar); [mtg.wtf](https://mtg.wtf/card/pmoa/77/Stonehewer-Giant-Avatar). Current Oracle: "Whenever a creature you control enters, create a token that's a copy of a random Equipment card with mana value less than that creature's mana value. Attach that Equipment to that creature."
- An old wording bug: the Stonehewer avatar once read "less than or equal to" while MTGO actually used "less than" — [CoolStuffInc 2011](https://www.coolstuffinc.com/a/mojhostos)
- MoJhoSto rules and tips — [CoolStuffInc, Robby Rothe, Jan 9 2011](https://www.coolstuffinc.com/a/mojhostos):
  - 60 basics plus all three avatars.
  - Jhoira has no once-per-turn limit; Momir is once per turn.
  - Favor sorceries over instants; take a cantrip if all three Jhoira options are bad.
  - Avoid Islands (Islandwalk; blue activation costs are rare).
  - Turn 1 Paradise Mantle off a 1-drop is the best Stonehewer start.
  - If you can't kill this turn, make the opponent discard.
- Starting totals (inference from the modifiers): Momir +4 life and Stonehewer −5 life gives 19 life; Jhoira +1 and Stonehewer +1 hand give an 8-card hand. Source for the modifiers: [Scryfall API](https://api.scryfall.com/cards/named?exact=Stonehewer%20Giant%20Avatar); [CoolStuffInc 2011](https://www.coolstuffinc.com/a/mojhostos)
- Arena variants: Momir Planeswalker (2019; 36 WAR planeswalkers plus basics) — [Hipsters of the Coast](https://www.hipstersofthecoast.com/2019/05/guide-to-momir-planeswalker-on-mtg-arena/); Oko's Madness (Throne of Eldraine era, a similar random-generation event) — [MTG Arena Zone](https://mtgazone.com/okos-madness-festival-of-the-fae-event-guide/) (seen in search results only, not fetched)
- Paper cube variants: Kranny's 615-card Momir Basic Cube (2012) with two activations per turn and no whammies — [CoolStuffInc 2012](https://www.coolstuffinc.com/a/mattkranstuber-042012-momir-basic-cube); [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame). A Riptide Lab "Momir Vig Cube" thread exists — [Riptide Lab](https://riptidelab.com/forum/threads/momir-vig-cube.39/latest) (not fetched)
- Prismatic is a separate historical MTGO casual format (250-card, five-color singleton). Momir overtook it in popularity; it is not a Momir variant — [MTG Salvation](https://www.mtgsalvation.com/articles/15979-momir-basic-60-luck-40-skill-100-awesome)

### Inferences
- Printer pools to precompute for these variants:
  - instants (`t:instant`) and sorceries (`t:sorcery`), with any MV, three at a time for Jhoira
  - Equipment (`t:equipment`) by MV, "less than the creature's MV," for Stonehewer
  - a "planeswalker" deck add-on like Momir Planeswalker (paper: players bring the walkers)
- "Momir Pauper" (common creatures only, via Scryfall `r:common` or `is:pauper`-style filters) and "Momir EDH" (a Momir emblem added to Commander) are plausible house toggles. I found no standardized published rules for either.
- Planechase integration would only need the planar die and planes, which are physical; no Momir-specific source exists.

### Gaps
- I found no sources for "Momir Pauper," "Momir EDH," Duel Commander Momir variants, or Planechase Momir. Treat any such rules as house rules.
- Per-MV counts for Equipment, instants, and sorceries were not queried.
