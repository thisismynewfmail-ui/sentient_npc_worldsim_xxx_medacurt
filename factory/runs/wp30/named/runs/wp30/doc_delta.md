# WP-30 (part one): what the docs must say once `fp/wp30` is merged

The quotes are from the docs on `fp/docz` (the newest text; docs/hollow.md 1781 lines). Where a quote is not found the paragraph under the named heading is meant.

## docs/hollow.md

### "Files"
* `beat2.py`: "a v2 hive's beat, in the design's order" -> add ", called by `HollowManager._hive_beat`".
* `background.py`: add to its row: "; women led to a pen when no bed is free, the loose met on the halls' round, moves landing between two beats".

### "The factory's ledger (economy.py, beat2.py) - v2 hives", first paragraph
Replace from "**None of it runs in the game yet**" to the paragraph's end ("... no `levels` or `moves` message is sent.") by:

> It runs in the game for every hive of generator 2 (the section "The wiring" below); a v1 hive keeps v1's beat, frozen as `manager._hive_beat_v1` (tests/test_hive_v1_pin.py, R-11 of tests/test_hollow_registry.py, E11 of
> tests/test_hollow_economy.py). A founding sets the ledger up (`economy.init_eco`); a v2 hive of a save from before the ledger gets one at the load, its device records their kinds' newer state keys (`st0`), its pens their deck.

### The same section, the paragraph on the per-beat scope
"... and so its table stays, until a world's unload clears them (nothing does yet) or another hive of the same id has its first beat." -> "... and so its table stays until the world is unloaded - `HollowManager.shutdown` lets go of
both (`economy.forget()`, `background.forget(hives)`) and of every module's tables that offers a `forget` - or another hive of the same id has its first beat."

### "The Cantor v2's allocator"
"The Cantor v2 (not called yet: `cantor.decide` staffs every hive by v1's rules) decides from a snapshot" -> "The Cantor v2 decides from a snapshot".

### "Logistics v2"
Any "every one in the game today" about v1's logistics: "every v1 hive's". To "**The vault-read API**" add: "`after_beat` is called by the manager right after a v2 hive's beat, `mirror` before a hand reaches into an open vault chest and
`reconcile` right after it (`interact.Interaction._vault`), and when a vault is broken open (`manager.on_block_broken`): a thing the hive has used, or another hand has taken, is never handed out twice
(`eco["stats"]["looted_short"]` stays empty: tests/test_hollow_factory_world.py)."

### "The background", the bullet "Pending moves": add at its end
> A move may also go to a pen (`background.to_pen`; `"to": "pen:<id>"`, no slot; an order for a Keeper in the world): the nearest lit pen with room, those on their way counted, another one if it has filled up or gone dark when she gets there.
> So nobody is left between two places, watched or not:
> * `foresee` (in the beat of a decision): the sessions that end before the next decision are told to the Cantor at this one, as "done"; her move out of the world still lands at her session's end, not before.
> * `turned_away` (right after the decision; the manager's `_hive_beat`): whoever's session is over and got no place of rest goes to a pen.
> * `catch`: a captive loose in the halls out of the world is met on the round of the hive's Keepers and Sentinels (300 clock s shared by them, never under 25) and led to a pen - not one who got out past the walls, not one the vital floor watches, nobody once they
>   are all dead.
> * `land_between(H, hive, now)`: one move that is due lands in a tick between two beats (the manager, when no beat ran in the tick) and is told to the next beat's ledger with its time, so a hive whose beats stand 20 or 120 clock s apart lands all its Cantor decides.

### The same section, the bullet "The I/O queue", last sentence
"`io_moves(H, hive)` is the allocator's budget of moves out of the world a decision (at most 6: what the beats until the next decision can land)." -> "`io_moves(H, hive)` is the allocator's budget of moves out of the world a decision: 6 for every 30
clock s until the next one (6 / 8 / 24 near / far / remote), less what is due and has not landed, so a hive decides as much an hour at every distance; for a caller without `lands_between` (stand-ins) what the beats alone can land, at most 6."

### A new section after "The background": "The wiring (manager.py) - v2 hives"
> `HollowManager.step` runs every hive's beat. A v1 hive's as it always was (a clock second near, 20 far). The factory hives' by `background.due`: near about once a real second, 20 clock s far, 120 remote - at most one hive a tick, the one waiting longest first,
> so three hives side by side never share a tick; a long gap (the admin's clock, a sleep, a world loaded after a pause) is lived in steps of at most a game day, one a tick; a clock set back takes the hive's own clocks back with it (`_beats2`). In a tick without a
> beat one move that is due lands (`_land_between`).
>
> `_hive_beat` of a v2 hive: `beat2.run`; `background.turned_away`; the vault chests (`logistics.after_beat`); the `moves` message; what the hive has learned of faces on its Masks (`_face_learned`: study `mimic` lowers a Mask's tells by up to 0.4 of them, for
> whoever looks and in the browser). The levels message goes out every 2 real s near the player when it changed, the moves message when its list changes and once empty when nobody is on her way any more; a browser that joins gets both.
>
> **Who carries a move out** (`_keep_pace`, once a second for the factory hive the player is in or by). The ledger, the machines' sessions and the Cantor's decisions run in clock seconds; the hive's people walk in real ones. So they carry out what the player can
> see - someone in the room they stand in, in a room open to it, or within 14 m on their deck - and what a Keeper has already taken up; an order for a captive out of sight is walked out of the world: she leaves it, her move goes by its legs, her place's stand-in and
> her walk are drawn by the browser, and she is back in the world where she was led to (or as soon as the player comes to see her place before). A Keeper on his way to her is waited for 90 clock s past the walk's reckoning, 15 past her session's end; nobody in sight, on a
> cord or beside the Keeper who has come for her is ever taken out of the world. From a clock twice its pace on only what is within 14 m counts as in sight, and the loose are met by the clock as well - never one a hand has freed.
>
> `on_block_broken` in a v2 hive: a device by its framework, a vault booked (`mirror`, `reconcile`), anything else through `growth.on_block_broken` (a hole in a wall is a wall for its Wrights to mend). The admin's `{"t": "hollow_admin", "op": "power", "hive", "v"}`
> holds a hive's power (every deck's bank) at v until v 1 lets it go. `unload` / `shutdown` let every table of the factory's modules go.

### "The hive's people"
Add: "Nobody under eighteen goes into a hive's ground by the game's own doing: a walk there is refused at its start (`route.minor_refused`), a pursuit lets go at the pad - a silent (dead) hive's too."
"nobody pregnant" is `nopreg`'s text; the three doors in manager.py (`take`, `abduct_record`, `ufo_check`) ask `hollow.takeable` / `takeable_id` now.

### "Hooks into the rest of the game"
In the list of the snapshot's fields: after "`band`" add "`tend` (what a unit's hands are at: chores.tend_of), `called` (a captive walking a call: chores.called_of) - both only once those modules are there and only while they are so".

### "Persistence"
"and - once its ledger runs - `eco`" -> "`eco`"; add "`moves` to a pen are saved like any other".

## docs/client.md

* The devices' module, "Two doors wait for their callers: `pickDevice(ray, max)` (...)": the use key asks it now (`web/js/player.js`): where no block under the crosshair answers - a machine's body stands over, beside or under its anchor block, or hangs from the
  hall's ceiling - the machine nearest on the ray within 7 m opens at its anchor (`use_block` at the anchor's cell); a block in the hand is then not placed against it unless the player sneaks. (`decks` was called by WP-25.)
* The `moves` message: the manager sends it; `conduits.js` draws the walkers.

## docs/testing.md

* A new row: | `python tests/test_hollow_factory_world.py` | `--unit` ~10 s; `--world [seed]` ~5 min (heavy) | the wiring: the real `HollowManager` over a stand-in session (17 sections, listed in the file), then three factory hives founded in a headless world, two game days
  at 40x with the player flown over their decks and a save and a load between them, the same two days with nobody near: every stock within its cap, every line running or its fallback, nobody dead, lost or left in the corridors, the messages, a growth completed,
  the beats' cost, the twins. `--live=all` or `--live=<kinds>` builds the factory's own kinds too; `--keep` keeps the worlds. |
* tests/test_hive_gen2.py's row: the quick run on the reserved view (wp31s's stubs) is unchanged by this package.
