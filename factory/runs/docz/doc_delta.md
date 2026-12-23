# DOCZ - doc delta: what the closer of I-A to I-C leaves for others

DOCZ edited the four shared docs itself (`docs/hollow.md`, `docs/testing.md`, `docs/client.md`, `docs/README.md`), so it
has no text of its own to apply there. This file holds three things: text for files that were not DOCZ's, the texts in the
four docs that change when something is wired, and what the unmerged packages' deltas will find.

## 1. Text for other files (not applied: not DOCZ's files)

| target | the text is in | what it says |
|---|---|---|
| `docs/npc-mind.md`, "## The NPC Display Stand", after the bullet "**The pose envelope**" | `runs/wp08/doc_delta.md` section 16 | a bullet: a stand holding one of the Hollow's captives is the hive's study while she is theirs |
| `docs/factory-design/design/errata.md` | `runs/wp04/doc_delta.md` section 5 | three rows on the panel maths |
| `docs/factory-design/design/client_arch.md` 3.1, 0.4 / 3.8, 11.1 #4 | `runs/wp18/doc_delta.md`, "docs/factory-design (CLIENT)" | the KIND v2 fields `origin`, `atOf`, `variant`, `sig`, `hx`, `sound.fn`; the build rule; the heap measure. The last two are marked for the coordinator |
| `tests/data/words_allow.txt` | below | four entries match nothing any more |

The four stale allow-list entries, as `tests/test_hollow_words.py` reports them: line 347 (`captive_lines.py`), 349
(`dev_basic.py`), 353 (`devpanel.js`) and 355 (`docs/hollow.md`). Each can go with its comment line. A stale entry is a note
in the suite, never a failure.

## 2. Sentences that must go when a thing is wired

`grep -nE "\byet\b|not wired|[Nn]o browser code|nothing sets|nothing moves them" docs/hollow.md docs/client.md docs/testing.md`
finds them.

| who | file | what to change |
|---|---|---|
| whoever finishes the chunk tile (`runs/wp13/handoff_chunk_hdev_tile.patch`; KITC or WP-30 by KITC's notes, point 5) | hollow.md | "Device tiles": "`lk` and `g` do not go out yet" and the rest of that sentence |
| the same | client.md | the stand-ins: "the chunk's tile does not carry `lk` yet" |
| WP-21a | hollow.md | "Files": `panel.py` ("Not wired into the game yet"), `panel_text.py` ("no kind has any yet"). "Panel v2's engine": "It is not wired into the game yet" and the sentence after it. "Panel v2 in the browser": "what the server sends today"; "no server sends it yet" (`free_panel`) |
| WP-21a | client.md | "The device panel": "a v1 spec (what the server sends today)" |
| WP-21a | testing.md | the panel row: "before the framework routes the panel to it" |
| WP-22 | hollow.md | the allocator: "not called yet: `cantor.decide` staffs every hive by v1's rules" |
| WP-30 | hollow.md | "The factory's ledger": "None of it runs in the game yet" and the two sentences after it; "Logistics v2": "every one in the game today" |
| WP-16, WP-24 | hollow.md | "Files": the row of the stubs `growth.py`, `ambient.py`, `social.py` ("to be filled") |
| WP-25 | hollow.md | the plan message: "No browser code reads it yet" |
| WP-25 | client.md | "Two doors wait for their callers" (`decks`; `pickDevice`, whose call in player.js has no owner); `uFloorY`: "nothing sets it yet"; `uTone` / `uSheen`: "nothing moves them yet" |
| WP-25 | testing.md | the shaders row: "The terrain's living-hall uniforms do not exist yet (skipped by name)" |
| WP-25 with WP-26 | hollow.md | the effects: "the browser does not draw them yet" (goods capsules: WP-25 the trip, WP-26 the sound and the irises) |
| WP-31 and the waves | hollow.md | "The factory below": "the fourteen today"; the consoles map: "stays empty until those kinds are built"; `tools/hive_plans.py`: "a kind the game has no device for yet" |
| WP-31 and the waves | client.md | `poses_all.js`: "none is listed yet"; the kinds' modules: "all four empty today"; the part library: "the fourteen of today use the plain shapes" |

Who does what was read from the branches as they stand today (`git grep` for the call), not only from the plan.

## 3. What the unmerged deltas will find

Checked by looking up each delta's old text in the docs as they stand on `fp/docz`. Everything not listed here still matches.

| delta | what stands there now |
|---|---|
| wp14-r2 (in `runs/wp14/doc_delta.md`) | that file differs from the copy DOCZ applied (`docs/factory-build/runs/wp14/doc_delta.md`) in four places, all of them wp14-r2's: lines 116-125 (anyone under 18 found in a hive is put at its gate spot; the NPC manager's own rule), the `test_hollow_plan_msg.py` row, the `test_hollow_town_watch.py` row and its time. Apply those four with wp14-r2 |
| wp14r3 | fragments (a) and (b) of the town watch row are wp14-r2's text: apply wp14-r2's first |
| wp15r3 1b | the correction is already in, in one sentence ("so no take made after it is outrun by that beat's draws ..."): its last words differ from the delta's old text. The bullet about a hoard thing is not in |
| wp16 1a | the stubs' row reads "stubs the v2 beat already calls (to be filled)" |
| wp24 1 | "the Echo Cistern's probe" already reads "plate" |
| wp25 8 | the sentence reads "The terrain's living-hall uniforms do not exist yet (skipped by name)" |
| wp26 8 | the snapshot table's last row (`mark`) is WP-08's text now, with a `band` row before it: append after it |
| wp27 3 | the client page's "Checks" bullet lists nine suites now: add to it rather than replace it |
| any that name the client page's "Devices" bullet | it is several bullets now: "Devices", "A frame of the devices", "The kinds' modules", "The part library", "Materials v2", "The materials' shared uniforms", "The device programs", "The device panel", "The glyph script" |

WP-31: the hand-written kinds table in hollow.md has one row for each kind of the registry, but in the page's old order: the
cradle stands before the loom and the Memory Loom, and the Echo Cistern before the vine. A check that compares the order as
well as the kinds needs the generated table first.
