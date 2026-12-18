# WP-02 doc delta (plan 4.6)

WP-02 holds `docs/hollow.md` and `docs/testing.md` until MG1 (plan 4.6, Appendix A), so the text below is already
**applied on `factory-gen`** (commits b1c0d85 / e28eeef of part 1; 313fec0, d48859c, 6507ec4, e4c9b72 of the first
builder of part 2; b79d879 and 1d25025 of the second; c08e48e, 4960fe4 and 0d50a82 of the repair round). It
is listed here so the closer of phase I-C knows what changed and need not apply it again. Nothing for `docs/client.md` or
`docs/README.md`.

## The repair round (after the verifier's FAIL) - applied on factory-gen

* `docs/hollow.md`, "The world option and the roll": a v2 roll looks at every town before it gives up and logs a
  shortfall ("The Hollow found room for only 2 of its 3 hives").
* `docs/hollow.md`, "The factory below", **Founding** bullet: `found.driven` is the thread's question (the tick runs on
  another thread than the loop's `Session.thread`), not `Session.running`; the game's loop keeps every budget "also in
  the tick it is in when quitting stops it".
* `docs/hollow.md`, **Routing** bullet: the doors are the plan's, their state the world's - a door broken by the player,
  or standing unlocked, is no door to anyone (`route.door_open`, nav's rule; a chunk not loaded or not yet stamped counts
  as shut); a keyless walker's routes are keyed on the doors open to her (no stale cache); a seal-door broken empties the
  hive's cache; `nearest_door` none while she has a way through; a called walk never through a *shut* door; rescuers
  through seal-doors only with the sigil "or broken ones".
* `docs/hollow.md`, **Keepers' orders** bullet: the vital floor's orders (`failing`) before every other, always; age from
  the first-posted `t0` (the floor renews `t`, never `t0`), at most 600 s' worth.
* `docs/hollow.md`, **Its doors never stand open**: "a door broken stays broken (no door to anyone, above)".
* `docs/testing.md`, row `test_hollow.py`: ~125 s; the Keepers' order choice on stand-ins, found.driven's thread rule, the
  broken-door escape, the activation check's seen halls. Row `test_hollow_route.py`: the doors' state read from the
  world (broken, unlocked, relocked; no cache cleared); a called walk never crosses a shut door.

## docs/hollow.md

1. **Files table** (anchor `## Files`, rows `hive_gen.py` / `stamp.py`) - part 1, b1c0d85: `hive_gen.py` is "the hive
   blueprint v1, frozen"; new rows `hive_gen2.py`, `hive2/` (generator v2); `stamp.py` gains "v2: per-column runs, a
   device's blocks only for the devices in the record, a queue for loaded chunks". Part 2 (e4c9b72): rows `found.py`
   (founding as a job, its worker process) and `route.py` (runtime routing).
2. **Founding, step 3** (anchor `### Founding`) - part 1, b1c0d85: the "Generator v2" paragraph.
3. **New section `### The factory below (generator v2: founding, siting, routing, activation)`**, after
   `### The hive's people (index flag ax)` (313fec0, 6507ec4, b79d879), bullets:
   * **Founding** as a job and its worker process (audit 3.4: never the chunk pool, never quietly a thread; `job.paths`,
     `H.found_log`); `found_hive()` at once for tests and tools; **a session ticked by its caller** (`found.driven`: the
     tick on another thread than the loop's - a test, a tool; c08e48e, was `Session.running` false) waits for its worker,
     its restores and its stamp queue in the tick, so a hive grows two ticks after its job begins, the same ticks every
     run (b79d879).
   * **Siting** v2 and F6's reasons (`site.REASONS`).
   * **At load**: the plan again from the seed; a far hive's plan and stamp from the worker (`_restore_later`).
   * **Routing**: segments and portals, `plan_route` and `who` (`KEEPER`, `CAPTIVE`, `CALLED`, `age`), the leg budgets,
     bad pairs, the cache; every walker: the castes (`HollowAction.route`, `route_eta`), a captive's escape
     (`nearest_door`; a lost leg planned again from where she stands, 1d25025), the crowned walk and the thrall's bolt,
     rescuers and kin searching (b79d879), **a captive's short walks** (`near_segs`, `LegWalk.go_short`, b79d879);
     `route_time`, `legs`.
   * **Never a minor inside** (audit C1(b)).
   * **`inside(hive, pos, pad)`** by the rooms; `hive["r"]`, `escaped_r`.
   * **Activation by deck** (`activation_order`; Keepers and Sentinels count no decks).
   * **Keepers' orders**: one Keeper to a captive, the claim renewed, a caught captive drawn on; **a v2 hive's order
     choice** (30 m a deck, 1 m a second waited, the vital floor's first, a gallery order last: `alien_mind.ORDER_*`)
     and why a medium hive's three Keepers cannot keep up with its Cantor (castes v2's crews, ECONOMY 6.4) (b79d879);
     Sentinels on their own deck.
   * **Its doors never stand open** (the walkers, the crowned walk, `_doors_warden`; never a slack door).

4. **The Tow Tether** paragraph (anchor `### The tow tether and the thrall crown (holds.py)`): the cord's hard limit - "where
   nothing can draw her - a ledge the holder climbed - she is set just behind it, as when it jumps" (1d25025).

## docs/testing.md

1. Row `test_hollow.py`: ~110 s; its v2 checks (founding in the worker process and the pickle round trip, the restore
   from the worker, the stamps, routes, the deck-3 walk within the path budget, the captive's escape shut and slack,
   `inside()`, activation by deck and the cap, the minor never activated inside); its worlds driven tick by tick
   (b79d879).
2. Rows `test_hollow_route.py` (~10 s; + the near_segs check, b79d879) and `test_hollow_site2.py` (~2 s).
3. Row `test_hive_gen2.py`: ~70 s on two cores; K-1 appended. Row `test_hive_v1_pin.py` (part 1).

## For later packages (not applied: outside WP-02's files)

* `docs/testing.md`, row `test_hollow_ufo.py` (whoever takes `runs/wp02/handoff_test_hollow_ufo.patch`): "the player is
  moved first to the town nearest the nearest hive when that hive is farther than 0.6 LIVE_R (a v2 hive needs more room
  than a world dense with towns has round its start)".

* `docs/hollow.md`, "Hooks into the rest of the game (hooks.py)": `cage_blame` reads the hive's reach + 16 - with the
  hooks.py patch in `runs/wp02/handoff_hooks_logistics.patch` (WP-08's successor's to apply).
* `docs/hollow.md`, logistics: the watch radius `max(96, r + 30)` and the belt sweep per belt line - with the
  logistics.py patch in the same file (WP-15's).
* Castes v2 (WP-23), when it lands its crews per deck: the "Keepers' orders" bullet's last sentence (why the Keepers
  cannot keep up) is then out of date - replace it with the crews' numbers.
