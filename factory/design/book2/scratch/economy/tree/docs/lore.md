# World lore

The stories the peoples of a world tell - of themselves, of each other, of their towns and of the ruins of the lost
age. Every new world gets them while it is made: a built-in lore engine writes them from the seed and the history, so
they never contradict the chronicle and the same world always tells the same tales. A world option, "Write the lore
with the language model", has the background LLM write new lore on top of it. The player reads it in the Journal's
Lore tab; people carry a line of their own people's lore into their conversations.

## Files

| File | What it holds |
|---|---|
| `sentient/world/lore.py` | `build_lore` (the built-in lore), `llm_lore` (the language model's), `book_view` (the Lore tab's view), `npc_line` / `legend_reply` (what a person knows), the culture tables `CULT` |
| `sentient/world/options.py` | the world option `llm_lore` (default off; in neither `MAP_KEYS` nor `HIST_KEYS`) and its line in `schema()` (`"probe": "llm"`) |
| `sentient/sim/session.py` | `create_session` / `make_lore` (written after `create_world`, before genesis), `load_session` (read back, or built for an older world), `Session.save_lore`, `Session.lore_book` (`GET /api/lore/book`), `Session.visible_civs` |
| `sentient/ai/llm.py` | `LLMClient.chat_sync(..., timeout=)` - a lore request may take longer than a chat reply |
| `sentient/ai/social.py` | `lore_line` in `persona_prompt`; the offline `legend` intent (`legend_say`) |
| `web/js/lorebook.js` | the Journal's Lore tab and the town's legends on "This town" (`renderLoreBook`, `townLegend`) |
| `web/js/menu.js` | the New World screen: the option's toggle (from the schema) and, while it is ticked, whether the LLM endpoint answers (`_nwProbe`, `GET /api/llm/probe`) |
| `tests/test_lore.py` | everything below, with a fake OpenAI-compatible server |

## How it works

### The built-in lore (`build_lore(seed, hist, wm)`)

Reads the history (`History2`, or a first-generation `History`) and the world map's sites; changes neither. It indexes
the chronicle once (`_Index`: events by civilisation, town and pair; people by civilisation; the names towns had before
they were razed and raised again under a new name - `tname(tid, year)` - so every past event is told with the name the
town had then). Each entity draws from its own random stream (`hash64(seed, "lore", kind, id)`), so the lore is the same
for the same seed and history - also after the history is saved and read back - and adding a town changes no other
town's tales.

* **Peoples** (`lore["civs"][cid]`, every civilisation, the hidden one too): an origin myth and a founding epic (from the
  culture's own myths, set in its seat, its land, the lost-age people nearest to it, its founding year - then what the
  chronicle records: who ruled when it opened in 1500, its first great entry, its fall); `values` (its strongest values
  as virtues, its weakest scorned, its government), `taboos` (the culture's, and one the chronicle gave it - a poisoned
  ruler, a plague, a razed town, the Gearborn Uprising); `gods` (the culture's god from `names.CULTURES` first - the same
  god books and prayers name - then spirits) and `faith` (by how devout it is); `customs`, `festivals` (the culture's, and
  one keeping a great work, a peace, a plague healer or a victory); `architecture` and `dress` (by culture, in three tiers
  of technology - so a hearth town of the future era is not thatch); `heroes` - real people of the chronicle and what they
  really did (the first ruler, the founder of the current house, the hero of the most feats of arms, the first inventor,
  a healer, an architect, a founder, a villain); `sayings` (the culture's, and one of its history - "Remember Elderhollow!");
  `summary`, the one line its people know.
* **Between the peoples** (`lore["relations"]["c1|c3"]`, every pair that met - `known` in a v2 history, shared events or
  trade otherwise): kin (same culture) or neighbours, their wars (each war from its declaration to its peace, its first
  conquest or razing; battles, whose line names no war, count toward the war being fought), settlers of one people raising
  a town on the ruins of the other's, trade compacts, the trade road and its goods, how they stand now, what each calls
  the other; a `kind` (war, enemies, rivals, reconciled, kin, partners, neighbours) and a `title`.
* **Towns** (`lore["towns"][tid]`): a founding legend (the seat of a people, settlers from the mother town under their
  founder, a monastery, a scavengers' camp, a ruin of the lost age, a hidden valley - and every time it was razed and
  raised again, by whom), a legend (its great work, plague and healer, disaster, conquest, the hero every child knows, a
  tale of a nearby site, or the culture's own ghost stories) and a landmark (its great work, or the culture's landmark
  "of" the town).
* **The lost age** (`lore["sites"]`, `lore["precursors"]`): each site tied to the people who raised it (when, what they
  were famed for, how they fell, its relic) and what the nearest town believes of it; each precursor people's rise and
  fall; the one whose heirs survive carries `heirs_note`, naming the hidden people.

Lore is a plain dict (`LORE_VERSION`), ~70 KB for a 2048 world, written in about 10 ms.

### The language model's lore (`llm_lore(llm, seed, hist, base, ...)`)

Only with the world option on. `make_lore` runs it on world creation's job thread (never the game thread); it returns a
changed copy of the built-in lore. Requests (`_llm_tasks`, most important first): one per people, the pairs with the most
shared history three at a time, the great towns five at a time, the most famous sites four at a time - each with a
compact summary of the facts (`_world_facts`, `_civ_facts`, `_rel_facts`, `_town_facts`, `_site_facts`; the hidden
people appear only in their own request) and one OpenAI tool with JSON-schema'd arguments: `record_civilization_lore`,
`record_relation_lore`, `record_town_legend`, `record_site_legend` (`LLM_TOOLS`). The batched tools take a list of entries
in one call (`stories`, `towns`, `sites` - many servers, llama.cpp among them, answer with a single tool call); a reply
with one call per subject is read too (`_entries`). Replies are read from their tool calls, or from JSON written in the
text (`_json_values`, then `llm.extract_json`). Every string is cleaned (`clean_text`: no
markup, no control characters, no out-of-character replies, cut at a sentence) and checked (`_merge`: only the ids that
request asked about; a hidden people's or town's name in a text anyone may read is refused; the chief god keeps its
name; hero tales only for the real heroes, by exact name) before it replaces the built-in text. Entries list the fields
the model wrote in `llm`; `lore["source"]` becomes `"procedural+llm"`, and `lore["llm"]` reports requests, answers,
fields, seconds, the model and why it stopped (`done`, `budget`, `unreachable`, `no tool use`).

Caps: `max_requests` (24), `budget_s` (120 s; no request starts with under 2 s left; each request's timeout is the
Settings timeout x 2.5, at least 30 s and at most what is left - `chat_sync(timeout=)`), Settings `concurrency` workers (at
most 3). The first request the endpoint does not answer (`chat_sync` returns None - unreachable, timed out, or switched
off) stops it, and so do three answers in a row with nothing usable in them: the built-in lore stands, merged with
whatever was written in time. Progress is reported with plain labels ("The storyteller writes ..."), not chronicle lines.
The endpoint should support OpenAI tool calling; a server that ignores the tools but writes the JSON in its text works
too.

### Progress and saving

`create_session`: with the option on, the land and history take 0.02-0.35 of the bar, the built-in lore 0.35-0.36, the
model 0.36-0.49; without it the history ends at 0.47 as before and the lore takes 0.47-0.49; genesis starts at 0.5. The
fractions only grow.

The lore is saved in its own file, `lore.json` (`Session.save_lore`, through the save writer), when the world is made.
It is not part of `history.json`: the history stays byte-for-byte what `create_world` makes (`tests/golden_v2.py` hashes
it) and lore can be rewritten without touching the chronicle. It never changes in play, so `Session.save` leaves it alone.
`load_session` reads it back; a world saved before lore existed (no `lore.json`, or a broken one) gets the built-in lore
then - deterministic, so the same as it would have had - and it is saved for it.

### What the player reads (`GET /api/lore/book`)

`Session.lore_book` gathers what the player knows - the known towns (`Session.town_known`), the visible peoples
(`Session.visible_civs`: every people but a hidden one, and a hidden one once any of its towns is found - that survives a
reload, unlike the civilisation's own `discovered` flag), the sites found (by explorers, by the player, everything in
creative mode) - and `book_view` keeps only that: peoples, their dealings (both visible), the known towns nearest first
(`?q=` by name, `?town=` one, `?limit=`), the sites found and the peoples of the lost age (`heirs_note` only once the heirs
are found). `?part=` sends one part (`peoples`, `relations`, `towns`, `lost`). The Journal's Lore tab (`web/js/lorebook.js`)
shows it in four parts - Peoples (unfolding cards), Between peoples, Towns (with a search) and The lost age - with a quill
on what the language model wrote; "This town" shows its founding and legend.

### What people know

`persona_prompt` (`ai/social.py`) adds one line: `npc_line` - their realm's `summary` when they are of its people (their
town's realm, else the one they were born to), their culture's otherwise. Asked for a legend, a myth, their gods, a
festival or the lore (`classify` intent `legend`, after every intent that does something), a person with no language
model answers with `legend_reply`: their people's origin, a saying, a festival, a hero, their town's legend or founding.

## How to extend it

* A new culture: add its entry to `CULT` (every key of an existing one: `folk`, `epithet`, `chief`, `origin`, `epic`,
  `spirits`, `taboos`, `customs`, `festivals`, three `arch` and `dress` tiers, `sayings`, `omens`, `landmarks`,
  `legends`, `schism`, `ruins`); unknown cultures fall back to `hearth`.
* A new kind of story: write it from the `_Index` (never from the present state alone when the past is meant: use
  `tname(tid, year)`), draw from the entity's own stream, and add it to `book_view` behind the same visibility rules.
* A new field the model may write: add it to the tool in `LLM_TOOLS`, clean and check it in `_merge`, mark it in `llm`.
* Run `python tests/test_lore.py`.

## Pitfalls

* Lore must never name a hidden people, their towns or the survival of the lost age's heirs in anything the player can
  read before they are found: the hidden civilisation's own entry and its towns are filtered by `book_view`, and every
  other text is checked by `test_lore.py`. The model is never told of them outside their own request, and `_merge`
  refuses a public text that names them anyway.
* Do not hang lore off `history.json` or the map: the generation-2 golden hashes cover them.
* Keep `build_lore` reading only: it runs on histories that are saved afterwards.
* The LLM pass runs on the job thread with helper threads; never call it from the game thread.
