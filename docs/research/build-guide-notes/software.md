# Momir Vig Printer: Software Guide (data, filtering, imaging, printer drivers, architecture)

Research date: 2026-11-16. Several findings below come from the researcher's own live checks rather than from documentation. The researcher downloaded and analysed Scryfall's `oracle_cards` bulk file dated 2026-11-16 and ran live `/cards/search` and `/cards/random` queries. These are marked "(researcher analysis)" and give the URL that was queried or downloaded. Points taken from training knowledge that were not checked against a source this session are kept under Inferences or Gaps and labelled.

---

## 1. Scryfall API: endpoints, query syntax, filters, headers and rate limits

### Takeaway
Online mode can use `GET https://api.scryfall.com/cards/random?q=<query>`, which is limited to 2 requests/second. Every request must send an accurate `User-Agent` and an `Accept` header. A working base query is `t:creature mv=N -is:funny game:paper -is:meldresult`. That query still matches cards whose creature type appears only on the back face, such as Westvale Abbey and Invasion battles. The client therefore has to check `card_faces[0].type_line` and re-roll when the front face is not a creature.

### Cited Findings
**Required headers and policy**
- Every request to api.scryfall.com must include a `User-Agent` header and an `Accept` header. The User-Agent must match the real usage context, for example `MTGExampleApp/1.0`. Scryfall says not to let HTTP libraries choose it. Browser JavaScript should leave the browser's own User-Agent alone. `Accept: */*` or `Accept: application/json;q=0.9,*/*;q=0.8` are both acceptable. The API is HTTPS-only with TLS 1.2 or better, and responses are UTF-8 — [Scryfall API docs](https://scryfall.com/docs/api)
- Data-use rules: no paywalling of Scryfall data, no pure repackaging or proxying, and the software must "create additional value". Image rules: don't crop off the copyright or artist name on card images; don't distort, blur, sharpen, desaturate or colour-shift them; don't add watermarks. When using `art_crop`, list the artist name and copyright elsewhere in the same interface — [Scryfall API docs](https://scryfall.com/docs/api)

**Rate limits (current page)**
- Hard limits are 2/second (500 ms) for `/cards/search`, `/cards/named`, `/cards/random` and `/cards/collection`. `/cards/manifest` is limited to 10/minute (6,000 ms). All other methods allow 10/second (100 ms). The file origins on `*.scryfall.io` (images and bulk files) have no rate limits. A 429 response limits access for 30 seconds, and ignoring 429s can lead to a temporary or permanent ban. Scryfall asks clients to cache for at least 24 hours. For gameplay data, a weekly download or one right after a set release "would most likely be sufficient" — [Scryfall Rate Limits](https://scryfall.com/docs/api/rate-limits)
- In practice the researcher hit a 429 after about 21 back-to-back `/cards/search` calls spaced 150 ms apart. The error text read "You are being rate-limited, try again after 60 seconds… FAILURE TO ACT WILL RESULT IN A NETWORK BLOCK". The cooldown in practice was therefore 60 s, not the documented 30 s (researcher analysis, [api.scryfall.com/cards/search](https://api.scryfall.com/cards/search))

**/cards/random**
- Parameters: `q` (full-text search filter), `format` (`json` | `text` | `image`), `face=back` (image format only; returns 422 if the card has no back), `version` (`png`, `small`, `normal`, `large`, `border_crop`, `art_crop`, `thumb`, `grid`, `display`, `crop`, `art`; the image default is now `display`) and `pretty` — [Scryfall /cards/random](https://scryfall.com/docs/api/cards/random)
- Live check: `q=t:creature mv=16 -is:funny` returned Draco (set `pls`, layout `normal`) (researcher analysis, [api.scryfall.com/cards/random](https://api.scryfall.com/cards/random?q=t%3Acreature+mv%3D16+-is%3Afunny))

**/cards/search and `unique`**
- `unique=cards` is the default. It "removes duplicate gameplay objects (cards that share a name and have the same functionality)". The other modes are `art` and `prints`. `include_extras` (tokens, planes and similar) defaults to false. `q` can be at most 1000 Unicode characters. `include_variations` defaults to false — [Scryfall /cards/search](https://scryfall.com/docs/api/cards/search)

**Syntax keywords relevant to Momir**
- Funny cards: "Un-cards, holiday cards, and other funny cards are findable with `is:funny`". Extras are hidden by default and so are "memorabilia" sets. `include:extras` shows everything — [Scryfall Syntax](https://scryfall.com/docs/syntax)
- Games: the `game:` keyword (paper, mtgo, arena) filters by a printing's availability, and `in:` covers "a card's availability in a game". `is:digital` finds prints that exist only on MTGO or Arena, and `is:alchemy` finds cards made for Alchemy — [Scryfall Syntax](https://scryfall.com/docs/syntax)
- Multi-face keywords: `is:split`, `is:flip`, `is:transform` (alias `tdfc`), `is:meld`, `is:leveler`, `is:dfc`, `is:mdfc`, `is:meldpart` and `is:meldresult`. Security stamp keywords: `stamp:acorn`, `stamp:oval`, `stamp:triangle`, `stamp:arena`. Universes Beyond: `is:universesbeyond` / `not:universesbeyond` — [Scryfall Syntax](https://scryfall.com/docs/syntax)
- `t:creature is:rebalanced mv=3` returned "didn't match any cards", so the guessed `is:rebalanced` keyword does nothing useful here. Alchemy "A-" rebalanced cards are digital-only and are already removed by `game:paper` or by the legality filter in section 3 (researcher analysis, [api.scryfall.com/cards/search](https://api.scryfall.com/cards/search?q=t%3Acreature+is%3Arebalanced+mv%3D3))
- `t:creature is:funny legal:vintage` returned zero cards. Black-bordered, eternal-legal Unfinity cards therefore do not count as `is:funny` and stay in a `-is:funny` pool (researcher analysis, [api.scryfall.com/cards/search](https://api.scryfall.com/cards/search?q=t%3Acreature+is%3Afunny+legal%3Avintage))

**Back-face pitfall (live)**
- `t:creature -is:funny game:paper mv=0` returned 23 cards. Two of them are transform cards whose creature side is the back face: "Westvale Abbey // Ormendahl, Profane Prince" and "Hostile Hostel // Creeping Inn" (researcher analysis, [api.scryfall.com/cards/search](https://api.scryfall.com/cards/search?q=t%3Acreature+-is%3Afunny+game%3Apaper+mv%3D0))
- `t:creature t:land -is:funny` returned 22 cards. Most are MDFCs with a creature front, such as Akoum Warrior // Akoum Teeth and Witch Enchanter // Witch-Blessed Meadow, which are valid picks. Westvale Abbey and Hostile Hostel are among them too (researcher analysis, [api.scryfall.com/cards/search](https://api.scryfall.com/cards/search?q=t%3Acreature+t%3Aland+-is%3Afunny))
- `t:creature is:meldresult` returned 6 cards: Brisela, Chittering Host, Hanweir the Writhing Township, Mishra Lost to Phyrexia, Ragnarok Divine Deliverance and Titania Gaea Incarnate. `t:creature mv=11 -is:funny game:paper` includes Brisela, Voice of Nightmares, so meld results have to be excluded explicitly (researcher analysis, [api.scryfall.com/cards/search](https://api.scryfall.com/cards/search?q=t%3Acreature+is%3Ameldresult))

**Image URIs and sizes (updated set of versions)**
- Classic versions: `png` 744×1040 (transparent, rounded corners), `small` 146×204 JPG, `normal` 488×680 JPG, `large` 672×936 JPG, `border_crop` 480×680 JPG, `art_crop` (size varies) JPG. Newer WEBP versions: `thumb` 146×204 (replaces small), `grid` 488×680 (replaces normal), `display` 672×936 (replaces large), `crop` 480×680 (replaces border_crop) and `art` 626×457 (replaces art_crop). `image_status` takes the values `missing`, `placeholder`, `lowres` and `highres_scan` — [Scryfall Card Imagery](https://scryfall.com/docs/api/images)
- In the bulk file, `image_uris` now holds small, normal, large, png, art_crop, border_crop, thumb, grid, display, art, crop and an alias `jpeg` that points to the normal JPG (researcher analysis, [oracle-cards bulk 2026-11-16](https://data.scryfall.io/oracle-cards/oracle-cards-20261116100201.jsonl.gz))
- Sample file sizes for one card (Nissa, Worldsoul Speaker): `normal` JPG 97,365 B, `art_crop` JPG 67,493 B, `art` WEBP 39,510 B (researcher analysis, [cards.scryfall.io](https://cards.scryfall.io/normal/front/a/4/a471b306-4941-4e46-a0cb-d92895c16f8a.jpg))

**Layouts and faces**
- Layouts `split`, `flip`, `transform` and `double_faced_token` always carry `card_faces`, and `meld` always carries `all_parts`. On transform and modal_dfc cards, the root object holds shared data and `card_faces` holds each side. The current layout list adds `prepare` ("cards with a prepared spell part"), `case`, `class`, `battle`, `prototype`, `mutate` and `front_card` ("an extra card that indicates a deck type") — [Scryfall Layouts and Faces](https://scryfall.com/docs/api/layouts)
- Images: in the bulk data, `modal_dfc` cards (for example Witch Enchanter) have no root `image_uris`, and each `card_faces[i]` has its own. `adventure` and `prepare` cards (for example Gollum, Silent Slinker; Adventurous Eater // Have a Bite) have root `image_uris`, and their `card_faces` hold text only (researcher analysis, [oracle-cards bulk](https://data.scryfall.io/oracle-cards/oracle-cards-20261116100201.jsonl.gz))

### Inferences
- A recommended online query string (URL-encode it):
  `t:creature mv={N} -is:funny game:paper -is:meldresult -is:digital`
  To also exclude eternal-legal Unfinity cards, add `-stamp:acorn` (that one only removes acorn-stamped cards) or `-set_type:funny` (unverified keyword; check it first). After each response, do the following:
  1. Take the front face: `face = card["card_faces"][0] if card.get("card_faces") and card["layout"] in ("transform","modal_dfc","flip","meld") else card`.
  2. If `"Creature" not in face["type_line"]`, re-roll, waiting at least 500 ms first.
  3. For images, use `card.get("image_uris") or card["card_faces"][0]["image_uris"]`.
- Back-face-only creature cards are only 79 of about 18k in the whole pool (section 3), so re-rolling costs little. It mostly affects MV 0–6, where Invasion battles and land transforms sit.
- A Python `requests` session for the online path:
  ```python
  S = requests.Session()
  S.headers.update({"User-Agent": "MomirVigPrinter/1.0", "Accept": "application/json"})
  r = S.get("https://api.scryfall.com/cards/random",
            params={"q": f"t:creature mv={mv} -is:funny game:paper -is:meldresult"}, timeout=10)
  if r.status_code == 429: time.sleep(60)  # back off; never retry immediately
  if r.status_code == 404: ...              # no cards at this MV (e.g. 14, 17+)
  ```
- An empty result from `/cards/random?q=` almost certainly comes back as HTTP 404 with a Scryfall `error` object. The researcher only saw the `/cards/search` version of this ("didn't match any cards") and did not check `/cards/random` itself. The firmware should handle "no creature at this MV" gracefully either way.

### Gaps
- Scryfall does not document whether `/cards/random?q=` is uniform over unique cards (oracle IDs) or over printings. See section 9.
- The API changelog URL (`/docs/api/changelog`) returned 404. The date Scryfall moved bulk files to JSONL-only and added the WEBP versions was not confirmed.
- The researcher did not test whether `-set_type:funny` or a front-face-only type filter exists in Scryfall syntax. No front-face-only filter is documented on the syntax page.

---

## 2. Scryfall bulk data: files, sizes, format, cadence

### Takeaway
As of 2026-11-16, Scryfall bulk files are gzipped JSONL, not one JSON array. `oracle_cards`, one object per oracle ID, is the right source file. It is 25.5 MB compressed and 211 MB uncompressed. Download it about weekly or after each set release from data.scryfall.io, which has no rate limit, and reduce it to a per-MV index of roughly 0.7–2 MB.

### Cited Findings
- The `GET https://api.scryfall.com/bulk-data` response objects now have the fields `object, id, type, updated_at, uri, name, description, jsonl_download_uri, compressed_size`. Older clients that read `download_uri`, `size` or `content_type` will break, because those fields are gone (researcher analysis, [api.scryfall.com/bulk-data](https://api.scryfall.com/bulk-data))
- Current files (2026-11-16), compressed: oracle_cards 25,489,471 B; unique_artwork 39,334,873 B; default_cards 81,193,635 B; all_cards 407,802,009 B; rulings 5,422,271 B; art_tags 13,427,689 B; oracle_tags 6,105,922 B. URLs follow the pattern `https://data.scryfall.io/oracle-cards/oracle-cards-YYYYMMDDHHMMSS.jsonl.gz` (researcher analysis, [api.scryfall.com/bulk-data](https://api.scryfall.com/bulk-data))
- The docs say "Each bulk file is a gzipped JSONL (JSON Lines) archive… just .gz, not .tar.gz". Files can be streamed line by line. They include tokens, planes, schemes, vanguards and funny cards. Bulk data is "only collected once every 12-24 hours", and file URLs "change their timestamp each day". The docs table shows Oracle Cards 24.3 MB, Unique Artwork 37.5 MB, Default Cards 77.4 MB and All Cards 389 MB — [Scryfall Bulk Data](https://scryfall.com/docs/api/bulk-data)
- Uncompressed, oracle_cards is 211,151,632 B and holds 39,297 objects. Layout counts: normal 33,785; art_series 2,411; token 940; transform 394; front_card 291; planar 207; saga 204; adventure 167; split 137; vanguard 107; scheme 102; modal_dfc 99; emblem 89; double_faced_token 80; prepare 72; class 35; mutate 34; flip 26; leveler 26; meld 21; prototype 21; host 20; case 15; augment 14 (researcher analysis, [oracle-cards bulk](https://data.scryfall.io/oracle-cards/oracle-cards-20261116100201.jsonl.gz))
- `/cards/manifest` is new and is limited to 10/min. The bulk docs suggest it for checking "anything that has changed on Scryfall" — [Scryfall Bulk Data](https://scryfall.com/docs/api/bulk-data); [Rate Limits](https://scryfall.com/docs/api/rate-limits)

### Inferences
- Choosing a file:
  - `oracle_cards`: one object per oracle ID. It has the right granularity for uniform Momir randomness and is the smallest.
  - `unique_artwork`: use it only for random art per card.
  - `default_cards`: use it only to aggregate "is this card in paper anywhere" across printings, which section 3 makes unnecessary.
- Streaming a reduction in Python uses stdlib only, so it runs on a Pi:
  ```python
  import gzip, json
  with gzip.open(path, "rt", encoding="utf-8") as f:
      for line in f:
          c = json.loads(line)  # one card object per line
  ```
- To refresh, call `/bulk-data` (10/s endpoint), compare `updated_at` with what is cached, and download only when it changed and the cached copy is older than 7 days.

### Gaps
- The uncompressed sizes of default_cards and unique_artwork were not measured this session.

---

## 3. Filtering offline: what counts as a Momir creature, plus current per-MV counts

### Takeaway
Filtering offline is more accurate than filtering online. Keep oracle objects whose front face type line contains "Creature" and that are not legal-irrelevant extras or meld results. Use `legalities.vintage != "not_legal"` as the "real paper/tabletop card" test, not `games`. That gives 18,151 creatures. MV 14 and MV 17+ have no creatures. MV 13 has one (Emrakul, the Promised End), MV 15 has four, and MV 16 has one (Draco).

### Cited Findings (all researcher analysis of [oracle-cards-20261116100201.jsonl.gz](https://data.scryfall.io/oracle-cards/oracle-cards-20261116100201.jsonl.gz) unless noted)
- **`games` trap.** In oracle_cards, each oracle ID is represented by a single chosen printing, and `games` describes only that printing. Palinchron is represented by `vma` (Vintage Masters, `games=['mtgo']`, `digital=true`). Phyrexian Juggernaut is represented by `td2` (`games=['mtgo']`). Both are real paper cards. Filtering oracle_cards on `'paper' in games` wrongly dropped 1,077 creatures, Crimson Kobolds and Polar Kraken among them.
- **Legality filter works.** `legalities.vintage == "not_legal"` correctly removes Alchemy and digital-only cards (661 non-funny creatures, for example Mine Security and Lukamina, Hawk Form) and 642 silver-border or acorn funny creatures. It keeps 69 eternal-legal cards whose set_type is "funny" (Unfinity / Unknown Event black-border cards such as Complaints Clerk and Atomwheel Acrobats). Vintage-banned cards are "banned", not "not_legal", so ante creatures and similar remain.
- **Layouts to drop before type checks:** token, double_faced_token, emblem, art_series, vanguard, scheme, planar, augment, host, reversible_card, front_card. `front_card` objects are memorabilia "deck type" cards from sets such as `fj25`, `fmsc` and `fjmp`, with set_type `memorabilia`.
- **Meld results** appear as their own oracle objects with layout `meld`: Brisela (MV 11), Mishra Lost to Phyrexia, Titania Gaea Incarnate, Hanweir the Writhing Township, Chittering Host and Ragnarok. Exclude any card whose `all_parts` entry for itself has `component == "meld_result"`, or exclude these names. Scryfall's equivalent filter is `is:meldresult` ([live query](https://api.scryfall.com/cards/search?q=t%3Acreature+is%3Ameldresult)).
- **Back-face-only creatures:** 79 oracle objects have "Creature" in the combined `type_line` but not on face 0. Examples are Westvale Abbey // Ormendahl, Invasion of Azgol // Ashen Reaper, Hostile Hostel // Creeping Inn, Azusa's Many Journeys // Likeness of the Seeker, and the Avatar "Legend of …" sagas. Exclude them. Momir uses the front face.
- **Front-face creature layouts kept:** normal 17,034; transform 246; adventure 132; prepare 67; modal_dfc 50; mutate 34; leveler 25; saga 22 (creature sagas); flip 20; prototype 19; meld 17 (meld fronts). These counts come from a slightly different paper-games pass, but the proportions hold.
- **Per-MV counts (front-face creature, vintage-legality filter, extras removed, meld results not yet removed):**
  MV0 21 · MV1 1,222 · MV2 3,584 · MV3 4,535 · MV4 3,916 · MV5 2,560 · MV6 1,352 · MV7 624 · MV8 204 · MV9 68 · MV10 36 · MV11 12 · MV12 11 · MV13 1 · MV14 0 · MV15 4 · MV16 1 · MV17+ 0. Total 18,151, or about 18,145 after removing the 6 meld results.
- **High-MV members:**
  - MV 11: Darksteel Colossus, Worldspine Wurm, Pathrazer of Ulamog, Metalwork Colossus, Rumbleweed, Primeval Protector, Ulamog the Infinite Gyre, Hypnox, The Pride of Hull Clade, Mycosynth Golem, Polar Kraken, plus Brisela (exclude).
  - MV 12: Icebreaker Kraken, Thrasta Tempest's Roar, Emrakul the World Anew, Nyxborn Behemoth, Lumbering Megasloth, Iname as One, Ghalta Primal Hunger, It That Betrays, Blightsteel Colossus, Hierophant Bio-Titan, Scion of Draco.
  - MV 13: Emrakul, the Promised End.
  - MV 15: Autochthon Wurm, Earthquake Dragon, Emrakul the Aeons Torn, Shadow of Mortality.
  - MV 16: Draco.
  - A live `/cards/search` sweep with `t:creature -is:funny game:paper mv=N` gave matching numbers: 13→1, 14→0, 15→4, 16→1, 17–20→0 ([api.scryfall.com/cards/search](https://api.scryfall.com/cards/search?q=t%3Acreature+-is%3Afunny+game%3Apaper+mv%3D15)).
- **MV 0 list:** Marketback Walker, Asmoranomardicadaistinaculdacar, Cryptic Trilobite, Phyrexian Marauder, Walking Ballista, Omarthis Ghostfire Initiate, Rograkh Son of Rohgahh, Chamber Sentry, Gobland, Stonecoil Serpent, Ugin's Conjurant, Endless One, Phyrexian Walker, Shifting Wall, Ornithopter, Hangarback Walker, Dryad Arbor, plus Memnite, Shield Sphere, Crimson Kobolds, Crookshank Kobolds and Kobolds of Kher Keep ([live query](https://api.scryfall.com/cards/search?q=t%3Acreature+-is%3Afunny+game%3Apaper+mv%3D0)).
- **X costs:** 120 front-face creatures have `{X}` in their cost, for example Walking Ballista, Endless One and Benevolent Hydra. Scryfall's `cmc` already counts X as 0, which is why Walking Ballista (`{X}{X}`) has MV 0.
- **No mana cost:** Asmoranomardicadaistinaculdacar, Gobland and Dryad Arbor have an empty `mana_cost` and `cmc` 0, and they appear in MV 0.
- **Adventure, prepare and split cards:** Scryfall's root `cmc` is the main (creature) half's MV. For example, Gollum, Silent Slinker // Meager Meal has cmc 4.0, matching `{3}{B}`.
- **Other projects' pool sizes, for comparison:**
  - MomirSunmi says "17,497 creatures" in its roll pool — [MagieAlex/MomirSunmi](https://github.com/MagieAlex/MomirSunmi)
  - Devin-Cooper/momir-printer builds `creatures.json` (about 4.7 MB, under 1 MB gzipped) from MTGJSON AtomicCards — [Devin-Cooper/momir-printer](https://github.com/Devin-Cooper/momir-printer)
  - 1nfinia's ESP32-S3 build supports "CMC from 1 to 15" — [1nfinia/mtg-random-creature-printer-esp32s3](https://github.com/1nfinia/mtg-random-creature-printer-esp32s3). It cannot reach MV 0 or Draco.

### Inferences
- A reference filter in Python:
  ```python
  EXTRA = {"token","double_faced_token","emblem","art_series","vanguard","scheme",
           "planar","augment","host","reversible_card","front_card"}
  MULTIFACE_FRONT = {"transform","modal_dfc","flip","meld"}
  def front(c):
      return c["card_faces"][0] if c.get("card_faces") and c["layout"] in MULTIFACE_FRONT else c
  def is_meld_result(c):
      return any(p.get("component")=="meld_result" and p["name"]==c["name"] for p in c.get("all_parts",[]))
  def momir_eligible(c, allow_unfinity=True):
      if c["layout"] in EXTRA: return False
      if "Creature" not in front(c).get("type_line",""): return False
      if c["legalities"].get("vintage") == "not_legal": return False   # Alchemy/digital/silver-border
      if not allow_unfinity and c.get("set_type") == "funny": return False
      if is_meld_result(c): return False
      return True
  ```
  Use `int(c["cmc"])` as the MV.
- The 69 eternal-legal Unfinity / Unknown Event creatures (attractions, stickers) and Universes Beyond should be config toggles. Projects differ on this: Devin-Cooper's app has an "Include Un-sets" toggle ([README](https://github.com/Devin-Cooper/momir-printer)).
- In the UI, show 14 and 17+ as empty, or skip them. A Momir player can legally pay X = 14, but there are no creatures to make. Firmware should print or show "No creature with MV 14", not hang or retry forever.
- MV 13 and MV 16 each have exactly one card, so the result is deterministic. That is correct behaviour.
- Cards with "can't be cast" restrictions or no mana cost (Dryad Arbor, Asmor…, Gobland) are still creature cards with an MV, so they are valid picks. Momir creates a token copy and never casts the card.
- The format text "randomly chosen creature card with mana value X" is quoted in [MagieAlex/MomirSunmi](https://github.com/MagieAlex/MomirSunmi). The front-face rule for DFCs is from training knowledge of the Comprehensive Rules (about 712.8: off the battlefield, a DFC has only its front face's characteristics). The researcher did not re-check that rule this session.

### Gaps
- The researcher could not confirm how MTGO or Arena's official Momir pool treats Unfinity attractions, Alchemy, or digital-only cards. Arena's pool probably includes Arena-only cards. A paper build should decide for itself.
- The meld-result exclusion was checked by name against Scryfall's `is:meldresult`. The researcher did not check that `all_parts[...].component=="meld_result"` is set on every one of the six objects.

---

## 4. MTGJSON alternative and the SQLite approach

### Takeaway
MTGJSON's `AtomicCards` file (52.7 MB gzipped, updated daily) is the other common source and is keyed by card name. Many Momir projects use it. A small SQLite file or a per-MV JSON or binary index is the usual offline store.

### Cited Findings
- MTGJSON v5 build `5.3.0+20261116` (Meta.json). Sizes:
  - `AtomicCards.json.gz` 52,693,465 B
  - `AllPrintings.json.gz` 185,560,158 B
  - `AllPrintings.sqlite.gz` 227,431,036 B

  All were last modified 2026-11-16 06:1x GMT (researcher HEAD requests, [mtgjson.com/api/v5](https://mtgjson.com/api/v5/Meta.json)).
- Projects using AtomicCards:
  - Devin-Cooper/momir-printer: a Python script builds `creatures.json`, and a web app at momir.io prints over Web Bluetooth — [README](https://github.com/Devin-Cooper/momir-printer)
  - oboyone/mb_thermal_printer: extracts Scryfall IDs from AtomicCards, then downloads images into one folder per CMC — [README](https://github.com/oboyone/mb_thermal_printer)
  - SirPoonga/momir-summoner: a local SQLite card database — [README](https://github.com/SirPoonga/momir-summoner)
- MomirSunmi uses a PC build step that "turns Scryfall's bulk export into `momir.db` and `art.pack`". The DB build takes about 4 s for 30,423 cards — [MagieAlex/MomirSunmi](https://github.com/MagieAlex/MomirSunmi)

### Inferences
- AtomicCards is keyed by name and has no image URLs. Projects still need Scryfall for images, through `identifiers.scryfallOracleId` or `scryfallId`. That is why oboyone needs a second script to get image URLs. Scryfall oracle_cards gives text and image URLs in one file, so it is simpler.
- Index sizes from the researcher's prototype on the 2026-11-16 data:
  - `{oracle_id, name, mv, scryfall_id}` per card: 2.19 MB of minified JSON.
  - Card IDs only, grouped by MV: 0.71 MB.
  - Full print text (name, mana_cost, front type line, oracle text, P/T, MV): 4.85 MB minified, 1.02 MB gzipped.
  These numbers are measured on [oracle-cards bulk](https://data.scryfall.io/oracle-cards/oracle-cards-20261116100201.jsonl.gz).
- A suggested SQLite schema:
  ```sql
  CREATE TABLE card(oracle_id TEXT PRIMARY KEY, name TEXT, mv INT, mana_cost TEXT,
                    type_line TEXT, oracle_text TEXT, power TEXT, toughness TEXT,
                    artist TEXT, scryfall_id TEXT, art_file TEXT);
  CREATE INDEX card_mv ON card(mv);
  ```
  A uniform pick is `SELECT * FROM card WHERE mv=? LIMIT 1 OFFSET ?`, with the offset drawn from `random.randrange(count[mv])`. This avoids `ORDER BY RANDOM()` scans.

### Gaps
- The uncompressed size of AtomicCards was not captured, because the HEAD response gave no content-length.

---

## 5. Pre-downloading and pre-dithering images; storage

### Takeaway
The image fetch can be done once on a PC from cards.scryfall.io, which has no rate limit, and the results dithered to 384-px 1-bit art. That needs roughly 13 KB (art) to 26 KB (full card) per card uncompressed, so about 250–470 MB for 18k cards. RLE or PNG cuts this a lot. An SD card or Pi storage handles it easily. ESP32 internal flash does not.

### Cited Findings
- MomirSunmi stores "30,423 cards and 31,156 artworks, 427 MB on the device". `build-art` takes about 50 min, produces 407 MB and can be resumed. On Wi-Fi the device can resync new cards from api.scryfall.com and "dithers their artwork itself" — [MagieAlex/MomirSunmi](https://github.com/MagieAlex/MomirSunmi)
- oboyone downloads one folder per CMC, converts to monochrome BMP with ImageMagick, then to headerless PBM: `convert "$file" -threshold 50% -compress none pbm:-` — [oboyone/mb_thermal_printer](https://github.com/oboyone/mb_thermal_printer)
- Navis62/mb_thermal_printer's `scripts/convert_images.py` "converts downloaded JPGs to 384 px wide monochrome BMPs: sharpened, contrast-stretched, then Atkinson-dithered, which prints much better on thermal paper than Floyd-Steinberg" — [Navis62/mb_thermal_printer](https://github.com/Navis62/mb_thermal_printer)
- 1nfinia's ESP32-S3 project keeps a preprocessed record per card on microSD, with JSON display data and the printer payload (GBK + ESC/POS) in separate indexed files — [1nfinia/mtg-random-creature-printer-esp32s3](https://github.com/1nfinia/mtg-random-creature-printer-esp32s3)
- UnDeadCharger/MomirBasicDataPrep is a browser tool (Chromium only) that prepares an SD card or USB drive with all MTG creature data for a Momir printer — [README](https://github.com/UnDeadCharger/MomirBasicDataPrep)

### Inferences
- Size arithmetic, using Scryfall's documented sizes:
  - A `normal` image (488×680) scaled to 384 px wide is 535 rows. At 1 bpp that is 48 B/row × 535 = 25,680 B per card.
  - `art` (626×457) scaled to 384 wide is about 280 rows, so about 13,440 B.
  - For about 18,150 creatures: roughly 466 MB (full card) or 244 MB (art only) as raw 1-bit. Expect about 2–4x less with PNG/PBM+gzip or RLE.
  - Raw JPG `normal` at about 100 KB each is about 1.8 GB. Storing pre-dithered bitmaps is far cheaper than storing source JPGs.
- Download pacing: Scryfall says `*.scryfall.io` has no rate limit, but run 4–8 parallel workers anyway, make the job resumable, and key files by `oracle_id`. Use the `?<timestamp>` query in `image_uris` (it matches `image_updated_at`) to re-fetch only changed art.
- Use `image_status == "highres_scan"` where possible. A `lowres` or `placeholder` image should be marked for re-fetch at the next sync.

### Gaps
- The researcher measured no actual compressed size for a full pre-dithered corpus, because Pillow was not installed in the research environment. The figures above are arithmetic.

---

## 6. Image processing for 384-dot thermal output; layout

### Takeaway
Prints usually come out best with this pipeline: grayscale, then resize to 384 px wide with Lanczos, then contrast stretch or gamma (darken mids slightly), then a light unsharp mask, then Atkinson (or Floyd–Steinberg) dithering. Many builds print `art_crop` plus rendered text (name, cost, type, oracle, P/T), not the full card image. Small card text becomes illegible at 203 dpi.

### Cited Findings
- Atkinson dithering "prints much better on thermal paper than Floyd-Steinberg", per one project's experience — [Navis62/mb_thermal_printer](https://github.com/Navis62/mb_thermal_printer)
- rbaron/catprinter offers `mean-threshold`, `floyd-steinberg`, `atkinson`, `halftone` and `none` binarization. With `none`, the input must already be 384 px wide. Thermal energy is set with `-e` from 0x0000 (light) to 0xffff (dark) — [rbaron/catprinter](https://github.com/rbaron/catprinter)
- Devin-Cooper's renderer uses "Floyd-Steinberg (photos) or threshold (text/line art)". Its layout is card info (name, cost, type, text, P/T) with an optional dithered "[Card Art]" block, and the full card image is only previewed in the browser — [Devin-Cooper/momir-printer](https://github.com/Devin-Cooper/momir-printer)
- JPEGDEC has optional Floyd–Steinberg dithering to 1, 2 or 4 bpp output, plus fast 1/2, 1/4 and 1/8 downscaling during decode — [bitbank2/JPEGDEC](https://github.com/bitbank2/JPEGDEC)
- MomirSunmi: "Every slip is 88 mm, the long edge of a Magic card, margins included… The layout re-flows to fill or fit: reminder text goes before type is shrunk, and the artwork goes before any rules text is cut". It offers two layouts, QR-to-Scryfall or artwork with a small QR, and tests the device ditherer against the PC builder's (`tools/dithercheck.py`) — [MagieAlex/MomirSunmi](https://github.com/MagieAlex/MomirSunmi)
- Scryfall image rules ban blurring, sharpening, desaturating or colour-shifting card images and cropping off artist or copyright. When `art_crop` is used, list the artist and copyright elsewhere in the same interface — [Scryfall API docs](https://scryfall.com/docs/api)

### Inferences
- **Scryfall image-policy tension.** Thermal printing has to desaturate and dither. Sharpening, contrast stretching and cropping are explicitly listed as not allowed for "card images". For a personal device this is a licensing judgement, but follow the spirit of the rules:
  - Print the artist name (`artist` field) and "© Wizards of the Coast" on every slip that uses art.
  - Don't crop the credit line off full-card prints.
  - Don't add your own logos.
- **Paper geometry.** 384 dots / 8 dots per mm (203 dpi) = 48 mm printable width on 58 mm paper. A real card is 63×88 mm, so a 48 mm-wide slip is narrower than a card and fits a sleeve. 88 mm of length at 8 dots/mm is about 704 dot rows, the vertical budget for one slip. These numbers assume 203 dpi = 8 dots/mm; several printers are listed as "384 dots, 48mm" in [Devin-Cooper's table](https://github.com/Devin-Cooper/momir-printer).
- **Full card vs art + text.** A full `normal` image scaled to 384 px is about 535 px tall (about 67 mm), but its rules text is about 6–7 px tall, which is unreadable once dithered. Prefer `art` (626×457) or `art_crop` scaled to 384×about 280 (about 35 mm), plus rendered text. The text block then has about 420 rows (about 52 mm) to fill out an 88 mm slip.
- **A Pillow pipeline:**
  ```python
  from PIL import Image, ImageOps, ImageFilter
  def to_thermal(img, width=384, gamma=0.8, algo="atkinson"):
      g = ImageOps.grayscale(img)
      g = g.resize((width, round(g.height*width/g.width)), Image.LANCZOS)
      g = ImageOps.autocontrast(g, cutoff=1)                    # contrast stretch
      g = g.point(lambda v: 255*((v/255)**(1/gamma)))           # gamma=0.8 -> exponent 1.25 darkens midtones; tune per printer
      g = g.filter(ImageFilter.UnsharpMask(radius=1, percent=80, threshold=2))
      if algo == "fs": return g.convert("1")                    # Pillow default = Floyd–Steinberg
      return atkinson(g)
  def atkinson(g):
      w, h = g.size; px = [list(g.crop((0,y,w,y+1)).getdata()) for y in range(h)]
      out = Image.new("1", (w, h), 1); o = out.load()
      for y in range(h):
          for x in range(w):
              old = px[y][x]; new = 0 if old < 128 else 255; o[x,y] = new
              e = (old-new) >> 3
              for dx,dy in ((1,0),(2,0),(-1,1),(0,1),(1,1),(0,2)):
                  if 0<=x+dx<w and y+dy<h: px[y+dy][x+dx] += e
      return out
  ```
  Atkinson spreads only 6/8 of the error, so highlights and shadows clip and stay cleaner, which suits low-contrast thermal heads. Floyd–Steinberg spreads all of it (7/16, 3/16, 5/16, 1/16) and looks muddier. Ordered (Bayer 4×4 or 8×8) is fastest and deterministic, which helps on an MCU, but leaves visible cross-hatching. These algorithm descriptions are standard knowledge and were not fetched this session.
- **Text rendering.** Render text with Pillow `ImageDraw` in a TTF at about 18–22 px (2.3–2.8 mm) for oracle text, word-wrapped to 384 px, and threshold it (no dither). Bold names can be about 28–32 px. The printer's own fonts (ESC/POS Font A 12×24, 32 chars/line on 58 mm) are an alternative and use far less data, but they can't show mana symbols.
- **Mana symbols.**
  - Option (a): replace `{W}`, `{U}`, `{2}` and similar with text glyphs.
  - Option (b): fetch Scryfall's SVG symbols (`/symbology` API, not fetched this session) and rasterise them once to 1-bit 20×20 PNGs.
  - Option (c): use a symbol font such as "Mana" (andrewgioia/mana, not verified this session).
  Store about 70 symbol bitmaps; they are tiny.
- For front-face DFCs, print the front face's name, cost, type and text. Optionally add "(Transforms: <back name>)", because a transform creature's back face matters once it is on the battlefield. Get the back from `card_faces[1]`.

### Gaps
- No published side-by-side thermal print comparison of Atkinson, FS and ordered dithering was found beyond one project's claim. The best gamma and heat settings depend on the printer.
- The Scryfall `/symbology` endpoint and the Mana font were not verified this session.

---

## 7. Printer libraries and protocols (ESC/POS, Adafruit, Node, cat printers, Phomemo, Web Bluetooth/USB/Serial)

### Takeaway
For a USB, serial or network ESC/POS 58 mm printer on a Pi or PC, use **python-escpos** (maintained, 1.3k stars, pushed 2026-11-16) and `p.image()`, which uses GS v 0 raster. For BLE "cat printers" (GB0x/MXxx), use **rbaron/catprinter** or NaitLee/Cat-Printer. For Phomemo M02/T02, Devin-Cooper's protocol notes are a good reference. The Adafruit libraries are now **archived**. A phone-only build can use Web Bluetooth on Chrome or Edge for Android or desktop, but not on iOS.

### Cited Findings
- **python-escpos** (MIT, 1,330 stars, last push 2026-11-16) supports USB through pyusb, serial through pyserial, and network printers. Images go through Pillow. It uses `escpos-printer-db` profiles. Example: `Usb(0x04b8, 0x0202, 0, profile="TM-T88III")`, then `.text()`, `.image()`, `.cut()` — [python-escpos](https://github.com/python-escpos/python-escpos) (stats via GitHub API)
- **Adafruit Python-Thermal-Printer** and **Adafruit-Thermal-Printer-Library** (Arduino) are both archived (`archived=true`, last pushed 2023-05-16). The Python README says "THIS REPOSITORY IS ARCHIVED AND IS NO LONGER SUPPORTED OR MAINTAINED". Its setup example uses `/dev/serial0` at 19200 baud and the zj-58 CUPS driver — [adafruit/Python-Thermal-Printer](https://github.com/adafruit/Python-Thermal-Printer); [adafruit/Adafruit-Thermal-Printer-Library](https://github.com/adafruit/Adafruit-Thermal-Printer-Library)
- **Node:** Klemen1337/node-thermal-printer (MIT, 919 stars, pushed 2026-08-24). lsongdev/node-escpos (1,580 stars, last push 2024-09-13, so less active) — [node-thermal-printer](https://github.com/Klemen1337/node-thermal-printer); [node-escpos](https://github.com/lsongdev/node-escpos)
- **Cat printers:**
  - rbaron/catprinter (MIT, 862 stars, pushed 2026-05-26) is reverse-engineered from the iPrint Android app. It is Python over BLE, auto-discovers by advertised service, and is known to work with GT01, GB02 and GB03 — [rbaron/catprinter](https://github.com/rbaron/catprinter)
  - NaitLee/Cat-Printer (GPL-3.0, 663 stars) supports GB01, GB02, GB03, GT01, YT01, MX05, MX06, MX08, MX10 and MXTP. It has a Web UI, an Android APK and a CLI, and it is "no longer actively maintained". It points to the web app "kitty-printer" — [NaitLee/Cat-Printer](https://github.com/NaitLee/Cat-Printer)
- **Phomemo:**
  - Over BLE, models use GATT service `FF00` and write characteristic `FF02`. The M02 family uses `ESC @` followed by the preamble `1F 11 02 04`, `1F 11 24 00`, with 512-byte BLE chunks. The M04S family uses `1F 11 02 04` + `1F 11 37 96`, continuous media `1F 11 0B`, raw compression `1F 11 35 00`, and 205-byte chunks (MTU-3 = 244). Raster data is sent as `GS v 0`. M02 and T02 are 384 dots / 48 mm; M02S and M02 Pro are 576 dots. The official app uses L2CAP CoC, which Web Bluetooth and bleak on macOS can't use — [Devin-Cooper/momir-printer](https://github.com/Devin-Cooper/momir-printer)
  - vivier/phomemo-tools (GPL-3.0, pushed 2026-11-04) provides CUPS and Linux tools — [vivier/phomemo-tools](https://github.com/vivier/phomemo-tools)
- **Web Bluetooth:** momir.io runs fully in the browser on Chrome or Edge for Android or desktop. It is "Not supported on iOS — Web Bluetooth is unavailable on any iOS browser". Web Bluetooth needs HTTPS or localhost — [Devin-Cooper/momir-printer](https://github.com/Devin-Cooper/momir-printer)
- **Serial TTL printers:**
  - Common baud rates are 9600 (1nfinia ESP32-S3: 9600 8N1, ESP32 TX→printer RX, shared GND, separate printer supply; and the warning "Do not connect a 5 V printer TX output directly to an ESP32-S3 RX pin") — [1nfinia](https://github.com/1nfinia/mtg-random-creature-printer-esp32s3)
  - Raspberry Pi builds use 9600 or 19200 — [MoritzHayden/momir-basic-printer](https://github.com/MoritzHayden/momir-basic-printer); [Navis62/mb_thermal_printer](https://github.com/Navis62/mb_thermal_printer)
  - To find a printer's baud rate, hold FEED while powering on to print a self-test page. The Pi mini-UART's baud rate drifts with the core clock and corrupts bytes; use the PL011 UART or a fixed core frequency — [trentcraighart/momir-basic-printer](https://github.com/trentcraighart/momir-basic-printer)
- **Other platform examples:**
  - Sunmi V2 Android POS with a built-in 58 mm printer — [MagieAlex/MomirSunmi](https://github.com/MagieAlex/MomirSunmi)
  - Canon Ivy 2 ZINK over Bluetooth from an Android app, about 1 minute per print, calling the Scryfall API directly — [PauperPrincess/MomirsMachine](https://github.com/PauperPrincess/MomirsMachine)
  - A Haskell USB POS58 client — [achimkrause/momir](https://github.com/achimkrause/momir)

### Inferences
- **GS v 0 raster format** (Epson ESC/POS standard; from training knowledge, not fetched this session): `1D 76 30 m xL xH yL yH d1…dk`.
  - `m=0` is normal density.
  - `x = bytes per row` (48 for 384 dots), sent as xL/xH.
  - `y = rows`, sent as yL/yH.
  - Data is MSB = leftmost pixel, and 1 = black (burn).
  - Cheap printers have small receive buffers. Send bands of 24–255 rows, each with its own GS v 0 header, and pace serial writes. With 9600 baud, a 704-row slip is about 34 KB and takes about 35 s. Raise to 115200 if the printer allows (DIP switch or config tool), or use USB.
  ```python
  def gs_v0(img1bit):                       # PIL mode "1", width multiple of 8
      w, h = img1bit.size; bw = w // 8
      data = bytes(b ^ 0xFF for b in img1bit.tobytes())   # PIL '1': 1=white → invert
      for y0 in range(0, h, 255):
          rows = min(255, h - y0)
          yield b"\x1dv0\x00" + bytes([bw & 255, bw >> 8, rows & 255, rows >> 8]) + data[y0*bw:(y0+rows)*bw]
  ```
- **Choosing a library:**
  - USB, serial or network ESC/POS on a Pi: python-escpos (`Serial(devfile='/dev/serial0', baudrate=9600)` or `Usb(vid,pid)`), with `p.image(pil_img, impl="bitImageRaster")`. The parameter name follows python-escpos v3 docs from training knowledge; check it against the current docs.
  - BLE cat printers: catprinter (Python + bleak).
  - Browser on Android: a small hand-written Web Bluetooth writer modelled on Devin-Cooper's or kitty-printer.
  - Web Serial or WebUSB with a USB ESC/POS printer on desktop Chrome is another browser path. The researcher did not verify any project using it.
- **iOS users** need a native app or a Pi/ESP32 box that the phone controls over Wi-Fi (an HTTP UI), because Web Bluetooth is unavailable there.

### Gaps
- The researcher did not fetch the Epson GS v 0 reference or the current python-escpos `image()` signature. Treat the byte layout and parameter names as unverified against a source.
- The cat-printer packet format (0x51 0x78 framing with CRC8) was not fetched. Use rbaron's code as the reference.
- No current Web Serial or WebUSB Momir project was found. Support is Chromium-only, from training knowledge.

---

## 8. ESP32 specifics: index in flash or SD, HTTPS to Scryfall, JPEG decode, on-device dithering, memory

### Takeaway
An ESP32 can run the whole online flow, but it is tight. The flow is a TLS GET to `/cards/random` (2/s limit), parsing only a few JSON fields, downloading an `art_crop` JPEG of about 60–100 KB, decoding with JPEGDEC at 1/2 scale, dithering line by line, and streaming GS v 0 bands over UART. An ESP32-S3 with PSRAM makes this much easier. Offline, an ID-only index of about 0.7 MB fits in flash, but pre-dithered art needs a microSD card.

### Cited Findings
- JPEGDEC needs an MCU with at least 20 KB of RAM. It decodes from flash, RAM, SD or a custom source through callbacks. It supports baseline Huffman (grayscale or YCbCr), offers 1/2, 1/4 and 1/8 downscale, has SIMD for ESP32-S3, and does only DC-only thumbnail decoding for progressive JPEGs. It has built-in Floyd–Steinberg dithering to 1, 2 or 4 bpp — [bitbank2/JPEGDEC](https://github.com/bitbank2/JPEGDEC) (Apache-2.0, pushed 2026-11-14)
- TJpg_Decoder (Bodmer) reads JPEGs from SD, PROGMEM arrays, SPIFFS or LittleFS on ESP32, ESP8266 and RP2040. It uses about 3.5 KB of RAM workspace regardless of image size. It does not support progressive JPEGs or 8-bit (grayscale-only) JPEGs, and needs ESP32 Arduino core 2.0.0 or later. Last pushed 2023-12-11 — [Bodmer/TJpg_Decoder](https://github.com/Bodmer/TJpg_Decoder)
- The ESP32-S3 reference build reads a preprocessed card record from SPI microSD. It shows the CMC and printable-card count on an SSD1306 OLED, uses an EC11 encoder, and sends ESC/POS over UART at 9600 8N1. It is ESP-IDF C (`main.c`, `card_db.c`, `thermal_printer.c`), with a Python `card_data_builder.py` on the PC — [1nfinia/mtg-random-creature-printer-esp32s3](https://github.com/1nfinia/mtg-random-creature-printer-esp32s3)
- MoritzHayden/momir-basic-printer has an `esp32` branch as well as its Pi version. The Pi version downloads Scryfall data and dithers art on the device — [MoritzHayden/momir-basic-printer](https://github.com/MoritzHayden/momir-basic-printer)
- An `*.scryfall.io` image is roughly 67 KB (`art_crop` JPG), 97 KB (`normal` JPG) or 40 KB (`art` WEBP) for a sample card (researcher analysis, [cards.scryfall.io](https://cards.scryfall.io/art_crop/front/a/4/a471b306-4941-4e46-a0cb-d92895c16f8a.jpg))

### Inferences
- **HTTPS on ESP32:** use `WiFiClientSecure` / `esp_http_client` with a CA bundle. ESP-IDF's `esp_crt_bundle_attach` or Arduino's `setCACertBundle` avoids pinning one root that might rotate. Send `User-Agent: MomirVigESP32/1.0` and `Accept: application/json`. A TLS session uses about 40–50 KB of heap (training knowledge, not verified this session). Close the API connection before opening the cards.scryfall.io connection on a no-PSRAM ESP32.
- **JSON:** a full card object is about 5–10 KB (oracle bulk average is 211 MB / 39k ≈ 5.4 KB). Use ArduinoJson with a filter document so only `name, mana_cost, type_line, oracle_text, power, toughness, cmc, layout, artist, card_faces[0].*, image_uris.art_crop` is kept. Alternatively, call `/cards/random?format=text` for the text and a second call with `format=image&version=art_crop` for the image. That costs two rate-limited calls, which is still fine at about 1 call/s.
- **Format choice:** Scryfall's new default image version is WEBP (`display`). ESP32 libraries decode JPEG, so request `art_crop`, `normal` or `large` (JPG), never `art`, `crop` or `display` (WEBP). Check whether the JPG is progressive: JPEGDEC only thumbnails progressive files and TJpgDec rejects them.
- **Memory plan without PSRAM:**
  - Decode `art_crop` (about 626 px wide) at 1/2 scale to about 313 px, or decode full size and scale with a row accumulator.
  - Convert each MCU block row to grayscale and keep a 2-row (FS) or 3-row (Atkinson) error buffer of int16 × 384, about 2.3 KB.
  - Emit 48-byte packed rows into a band buffer (for example 24 rows = 1.1 KB) and send each band as GS v 0.
  - Total working RAM stays under about 30 KB plus TLS.
  - With PSRAM (ESP32-S3 N8R8 / N16R8), buffer the whole JPEG (about 100 KB) and the full 384×704 1-bit slip (33.8 KB) and render text into it as well.
- **Offline index on flash:**
  - Store a per-MV table of oracle IDs (16-byte UUID binary × 18.1k = about 290 KB, or about 0.71 MB as JSON strings) in LittleFS.
  - Card text, gzipped, is about 1 MB (section 4), which fits a 4 MB flash partition with care. A 16 MB flash part is comfortable.
  - Pre-dithered art (about 250–470 MB raw) needs microSD.
  - A good on-flash layout is `idx_mv{N}.bin`, a fixed-size record array with a byte offset into `text.bin`, which makes a random pick O(1) with no JSON parsing on the device.
- **Fonts on MCU:** pre-render nothing. Use Adafruit GFX-style bitmap fonts, or the printer's internal fonts with ESC/POS text commands, for the text. That saves about 20 KB per slip of raster data at slow baud rates.

### Gaps
- The TLS heap figures, the ESP32 TLS speed against Scryfall, and whether Scryfall's art_crop JPGs are baseline or progressive were not measured this session.
- The details of MoritzHayden's ESP32 branch (online vs offline) were not read.

---

## 9. Randomness and seeding

### Takeaway
Pick uniformly over unique oracle IDs at the chosen MV, not over printings. Using `oracle_cards` with `random.randrange(len(pool[mv]))` does that. Seed from a hardware or OS entropy source, never a fixed seed.

### Cited Findings
- `unique=cards` (the default) collapses printings to "gameplay objects" — [Scryfall /cards/search](https://scryfall.com/docs/api/cards/search). oracle_cards contains "one Scryfall card object for each Oracle ID" — [Scryfall bulk-data](https://api.scryfall.com/bulk-data)
- `/cards/random` docs say only that `q` will "filter the pool of cards before returning a random entry". They do not say whether the draw is weighted by printing — [Scryfall /cards/random](https://scryfall.com/docs/api/cards/random)
- MomirSunmi offers only the values a category actually has on its dial — [MagieAlex/MomirSunmi](https://github.com/MagieAlex/MomirSunmi)

### Inferences
- Use offline selection when uniformity matters. Online `/cards/random` might weight by printings or may not; this is undocumented. A heavily reprinted creature such as Llanowar Elves would be over-represented if it is weighted by printings.
- Python: `secrets.SystemRandom().choice(pool[mv])`. Avoid `random.seed(time)` on a Pi that boots without RTC or NTP, because it can repeat sequences after reboot. ESP32: `esp_random()` (true hardware RNG while Wi-Fi or BT is on; otherwise call `bootloader_random_enable()`), and map it with rejection sampling to avoid modulo bias:
  ```c
  uint32_t pick(uint32_t n){ uint32_t lim = UINT32_MAX - (UINT32_MAX % n), r; do { r = esp_random(); } while (r >= lim); return r % n; }
  ```
- Optional: a "no repeats this game" ring buffer, which would differ from MTGO-style independent draws. Make it a toggle and default it off for fidelity.

### Gaps
- No primary source was found confirming that MTGO or Arena Momir draws uniformly over unique card names. That is widely assumed but was not verified this session.

---

## 10. Recommended architectures

### Takeaway
There are three viable patterns:
- (A) Raspberry Pi with python-escpos, a weekly Scryfall bulk sync and local SQLite plus pre-dithered art. This is the most robust, works offline, and is what most GitHub builds do.
- (B) A browser or phone app with an in-page JSON index, art fetched from cards.scryfall.io, and Web Bluetooth to a Phomemo or cat printer. Cheapest, but Android or desktop Chrome only.
- (C) ESP32-S3 with a microSD index and art, plus UART ESC/POS. It is the smallest and fastest to boot, and can sync over Wi-Fi.

### Cited Findings
- Pi builds:
  - MoritzHayden runs as a systemd service with `config.ini`, an OLED, a rotary encoder and an MC206H printer — [MoritzHayden](https://github.com/MoritzHayden/momir-basic-printer)
  - oboyone uses a Pi 4 with a QR204 printer and three buttons — [oboyone](https://github.com/oboyone/mb_thermal_printer)
  - Stefan-Horst uses a Pi with a printer and a display — [Stefan-Horst/MtG-Printer](https://github.com/Stefan-Horst/MtG-Printer)
  - SirPoonga hosts a web app on the Pi so a phone can be the UI, with SQLite behind it — [SirPoonga/momir-summoner](https://github.com/SirPoonga/momir-summoner)
- Browser-only: momir.io works with no server, using a static `creatures.json` and Web Bluetooth — [Devin-Cooper](https://github.com/Devin-Cooper/momir-printer)
- Android POS, offline: an SQLite DB and art pack pushed over adb, with optional Wi-Fi resync — [MagieAlex/MomirSunmi](https://github.com/MagieAlex/MomirSunmi)
- ESP32-S3 offline from SD — [1nfinia](https://github.com/1nfinia/mtg-random-creature-printer-esp32s3)

### Inferences
- **Recommended pipeline** (offline-first, with the online path only for refresh):
  1. `sync.py` on a PC or Pi, weekly or after a set release:
     1. GET `/bulk-data`.
     2. Stream `oracle_cards` JSONL.
     3. Apply `momir_eligible()` from section 3.
     4. Write `cards.sqlite` (or `idx_mv*.bin` + `text.bin` for MCU) with `int(cmc)` as MV.
     5. Diff against the previous sync by `oracle_id` and `image_uris` timestamp.
     6. Fetch new art from cards.scryfall.io using `art_crop` JPG, or `normal` for full-card mode.
     7. Pre-dither to 384 px wide 1-bit PNG/PBM, keyed by oracle_id.
  2. `roll(mv)`: uniform pick from `count[mv]`. If the count is 0, print a "No creature at MV N" slip.
  3. `render(card)`:
     - Name and mana cost, with symbol bitmaps.
     - Art block about 280 rows, with the artist credit.
     - Front-face type line, then oracle text wrapped at 384 px with auto font shrink. Drop reminder text in parentheses before shrinking.
     - P/T right-aligned.
     - Optional QR to `scryfall_uri`.
     - Target about 704 rows (88 mm).
  4. `print(bitmap)`: GS v 0 in bands of 255 rows or fewer, then feed about 3–4 lines (and cut if the printer can).
- **Config toggles worth exposing:**
  - Include eternal-legal Unfinity (`set_type=funny` but vintage-legal).
  - Include Universes Beyond.
  - Art vs QR vs full-card mode.
  - Dither algorithm and gamma.
  - Printer heat or density: ESC 7 on Adafruit-style printers, energy on cat printers, `1F 11 02 xx` density on Phomemo.
- **The Scryfall data-use rules matter if the project is published.** Don't proxy or re-host the bulk data publicly; keep it a personal build cache. Credit the artist and Wizards on the prints.

### Gaps
- The researcher made no measured print-speed comparison across printers or transports (USB vs 9600-baud TTL vs BLE). The 9600-baud time is arithmetic.
