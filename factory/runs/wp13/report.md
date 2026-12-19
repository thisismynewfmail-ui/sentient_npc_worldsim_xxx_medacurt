# WP-13 + WP-20 report (FRAME bundle, I-C/I-D)

Branch `fp/wp13` (worktree `.claude/worktrees/fp-wp13`), from factory 76526d4. One bundle, two plan sections built in
order on one branch: WP-13 (registry sites refactor) then WP-20 (framework v2). allow.txt = both file lists. 10 commits,
all signed, all with the attribution lines; owncheck CLEAN (12 files: the 9 code/test files and the fixture tree).

## Commits

| sha | subject |
|---|---|
| 6558fa9 | WP-13: the bones read their KindSpec rows (dev_basic.from_spec, Kind.sp); CROWNED, RECOVERY and the held flags from the registry |
| aa4dd1c | WP-13: the Cantor's and the gallery's v1 sites read the registry; the echo and maw rows are where their decided text lives |
| b6fe828 | hooks.cage_blame: a hive's reach + 16 m (v1 still 60), not a fixed 60 m - WP-02's hand-off |
| 74362b6 | test_hollow_registry: R-1, R-2 exact, R-10 and R-11 on 12 recorded fixture hives (WP-13) |
| 97b54a0 | WP-20: the device record and tile v2 - spec v2 moved to the world, the static geometry, looks a place, the deck's power, the kind's temperature band, consoles, hold.k a slot |
| c62bf39 | tests/test_hollow_framework2.py: framework v2 proved world-free (WP-20) |
| b66a0c0 | WP-20: st published and stepped - devices.stepped reads the row's st steps (as each kind's shown passes them) |
| e926891 | WP-20: every tile stays chunk.hdev_tile's fields until its hand-off; Devices.state() is the whole tile v2 (TILE_V2) |
| 4504c97 | WP-20: a spec's integer cells stay integers when moved to the world (the walkers' cells as before) |
| 1f1b076 | WP-20: an old save keeps working - tests/data/save_v1 (made at M0) and tests/test_hollow_saves.py |

## WP-13 Registry sites refactor (FRAME, I-C)

### What changed (by site, economy_minds.md 4.5)
* **dev_basic bones** (`dev_basic.from_spec`, ECONOMY 4.1): the 14 bones carry no literal - label, noun, describe, pose,
  slots, free_label, free_s, draw, holds, capacity, recovery, verbs, needs_power, med_drift, passage, harsh and the body's
  touches, warmth, exertion, fed, stasis, conscious_floor are deep-copied from `kindspec.spec(kind)` (KeyError for a kind
  without a row); only `body_at` stays. Nothing moved: every registered kind's 22 attributes dumped at 76526d4 and after
  (scratch `out/wp13/dump_attrs.py`) are identical but `recovery` (True/False -> the row's dict/None, the same truth;
  every reader uses it as a bool - grepped) and `needs_power`/`med_drift` (absent -> explicit, the old defaults).
* **`Kind.sp`**: the row (`KS.SPECS.get(kind)`, None for the base or a test's own kind).
* **`devices.CROWNED`** = `kindspec.CROWNED`.
* **`update_held`'s flags** (`sitting`, `working`) and a faint's rest anim from the row's `body.posture`
  (`devices.held_flags` -> `kindspec.flags(kind, gen_of(hive))`; a kind without a row: none of them). The one v1 change:
  the Echo Cistern, seated since WP-08 (decisions.md), now sits (her comfort recovers) - WP-03 already recorded it.
* **`RECOVERY` -> `kindspec.recovery_for`** (F-3): `devices.RECOVERY = recovery_for(None, 1)` (manager.first_station reads
  it until WP-30); `Devices._let_out` takes `recovery_kinds(vital, gen_of(hive))` - a v1 hive the cradle then the berth
  for every vital, as before; a v2 hive its rows' v2 recovery (the berth takes no `air`: ECONOMY 8.2).
* **cantor v1**: `DOCTRINE_WANTS` removed (`_wants` = `resolve_to(("@wants",) + store_kinds(1), doctrine, 1)`); `_stock`
  is a loop over `exit_rules(kind, gen=1)` after the failing check (`cantor.exit_of`); pens -> `mend_kinds(1)` when
  failing; `_staff` = `staff_v1`; `_rested` looks in `staff_sources(1)` (score = its index + strain) with
  `rested(med, ("staff",))`; `_order`'s crowned destinations `CROWNED + kinds_with_hook("serve")`; `ask`'s recovery kinds
  `recovery_for(None, 1)`. No kind named by a string literal in cantor.py but the crown's task word "vine" (holds'
  vocabulary) and the order token "maw" (the intake) - a token scan in the suite proves it.
* **gallery**: `_rested` = `rested(med, ("show",))` + the body's checks; `_stock` takes specimens from
  `store_kinds(gen_of(hive))`.
* **kspec/echo.py, kspec/maw.py** (the sync with WP-08): the rows already held WP-08's decided describe and touches (and
  the echo's seat) - equal to the merged modules before the switch; dev_basic now reads them, their docstrings say so, and
  the test's DECIDED exemption is gone (R-2 exact for all 14).
* **hooks.cage_blame** (WP-02's hand-off, `runs/wp02/handoff_hooks_logistics.patch`, the hooks hunk only; the logistics
  hunk is WP-15's): `H.hive_at(n.pos, pad=16.0)`. Checked against the merged manager (`hive_at(pos, r=None, pad=0.0)`;
  `hive["r"]` only set by `_record2`): a v1 hive has no `r`, so 44 + 16 = the old 60 m exactly; a v2 hive its reach + 16.
  Tested in test_hollow_framework2 (59 m / 61 m for v1, 100 m / 107 m for a v2 hive of reach 90).

### Tests (tests/test_hollow_registry.py; WP-03's R-3, R-12 and tables kept)
* R-1 (blocks = rows), R-2 exact (KINDS = rows; AST scan: every bones class `@register @from_spec`, no class literal of
  the 22 row attributes; `from_spec` follows a changed row and never moves it; KeyError without a row; `Kind.sp`), R-10
  (`devices.CROWNED`; the stock kinds of `Devices.capacity`, `hive_gen.CAPTIVE_KINDS`, `hive2/table.KEEPING` are the rows
  that hold and count), the 4.5 token scan of cantor.py and gallery.py.
* R-11 on 12 recorded fixture hives (seeded on hollowstand's stand-in H; profiles put women just past and just short of
  every v1 mark, staff-fit stock in racks and cradles, failing out of the world, eased in the world, pens, stale/standing/
  pen/maw/stand orders): live `cantor._stock`/`_staff`, `manager.first_station`, `manager._prefill` vs
  `tests/fixtures/cantor_v1.py` - identical orders, puts, pens, records, logs, rng draws (seed 20261214: 18 standing
  orders, 48 moves, 828 first_station records, 2 prefills; seeds 1, 5, 7, 99, 31337 also green). Suite ~2 s (< 3 s).
* Mutations (scratch `out/wp13/mut_r11.py`): frame drained at 0.5, failing check dropped, harvest wants reordered,
  staffing mark 0.9, rested sources reversed - 5/5 caught.

## WP-20 Framework v2: records, tile, looks, decks, migration (FRAME, I-D)

### What changed (devices.py unless said)
* **F-14 records**: every new record carries `proc`, `p`, `locks`, `sab` (empty dicts) and `looks` (a slot); runtime only
  on Devices: `sent`, `holding`, `traces`, `logs`, `lockrt`, `say` (G-9: `say_at`, the last 8 `{t, name, key}`),
  `by_console` (+ the existing `panels`, `offers`). `published(dev)`: st shows only the row's st keys and GENERIC_ST;
  `private`/`set_private`/`migrate_record`: an older record's private st key is read in both places and moved to proc on
  the first write; `stepped(dev)`: a push decided by the row's st steps (== `dev_cradle.shown`, every v1 kind's own
  `shown(dev, steps)` passes its row's st - proved).
* **N-7**: `st.fault = 1` / `st.broken = 1` from the record; `gr`, `clue` generic.
* **G-1 looks**: CLIENT 4.1's grammar (`look_of_app`, derived exactly as WP-19's `lookOfApp`: hair length table, the first
  coloured top and its sleeves, a dress/robe/long top over the hips, skirt/shorts/trousers lengths, shoes, height/build/seed
  clamps, JS rounding), only from clothing and hair colours, height and build. Written at every put (live appearance,
  cached in `sm["hl"]`), put_record (the cache, else the record put_record loads anyway, once) and transfer; cleared at
  every release, release_record, put_record's move off the old place and a death out of the world; a place filled by
  another path (a restore) takes the index's cached look at the next tile.
* **3.8 tile**: `state()` = `{type, kind, dev, v, f, occ (<= 16), pw, st, cfg, lk, g}`; `g` set at `Devices.make`:
  `sc` (body_at frames minus the anchor's floor centre), `ax` (hub/gut/spire, the wheel centre, else the centroid of sc
  for a kind of many places, else omitted), `var`, CLIENT I-3's censer `h`, carillon `c`, lung `land`/`R` (RL 6.1 small,
  7.75 else: layout.md 4.2), heart `win`, spark `sp`, palate `seg` (+ `chute` 1 on the fold nearest its gut, computed in
  state()), lavage `len` (audit 2.1 #1). An old record without `g` gets it computed (not written) on read.
* **F-7**: `pw` = `economy.power_at(hive, dev)` (deck banks; deck 0 reads deck 1; v1 the hive's power), 0 while off.
* **F-9**: `temp_band(kind, gen)` = the row's `body.temp_band` (validated 30..41 C) replaces the fixed 35.9-37.7 clamp in
  `_body` (both clamps).
* **Devices.make**: spec v2 moved as the anchor is (layout.md 8.1): SPEC_CELL points (hub, hang, spire, gut, mask_seat,
  chute, console3, drum, pile; station when a point - a name is kept), SPEC_CELLS lists (path, walk, shaft, racks), `sc`
  with facings `(f + rot) & 3`, `gates`, `fp` re-normalised; the carousel's `wheel` and the carillon's `peal` (given on
  half-cells - the generator writes the wheel as hc = 48.5, 50.5 and sc as hc + r - 0.5) moved as points; deck, hall, var,
  tier, wall, sp kept; ints stay ints. `Kind.body_at` defaults to a slot's own `sc` cell (the stubs' bodies, WP-31).
* **N-4**: `Devices.at(cell)`: the anchor (and the cell above), a console (`hive["consoles"]`: "x,y,z" -> id, or a plan's
  list; a local id read as the hive's; built by `index_hive` into `by_console`), or a cell whose world tile is
  `{"type": "hpart", "dev": id}`; junk -> nothing.
* **P-5**: `pose_of(k, slot)`: hold.k is the slot's pose (a row's pose tuple: arbour/healer); `Devices.snap` (and through
  it `hooks.snapshot`) and the `hollow_hold` fx use it.
* **Audit 3.2**: `session_end` sets an older save's missing `ah["end_t"]` on the first touch (`_update_held`'s first
  update): now + what is left of her session (the kind's `session_s` hook if any - WP-21 -, else the row's cap_h or a
  shift's 8 gh; none for an uncapped hold), a 10-50 % grace spread by her id when overdue, never 0, never past; the scar
  reads faded (WP-08's mark_glows: proved on the M0 save).

### The plan defect: chunk payloads cannot carry lk and g (BLOCKED part, hand-off ready)
`sentient/world/chunk.py` (in no package's file list) builds a payload's device tile from a fixed field list
(`hdev_tile`), and test_hollow / test_hollow_safety require a chunk payload, a push and a join to carry the same tile field
for field. So `Devices.tile()` - the chunk's copy, every `hdev_state` push and `send_states` - keeps those fields, and
`lk`/`g` ride on it when `devices.TILE_V2` is True. `Devices.state()` always gives the whole tile v2.
`runs/wp13/handoff_chunk_hdev_tile.patch`: chunk.hdev_tile copies `lk` and `g` + `TILE_V2 = True` - one commit, both
suites stay green (framework2 proves the TILE_V2 path). Until it lands the browser gets no lk/g (no client reads them yet:
WP-18/19 are in flight).

### Tests
* `tests/test_hollow_framework2.py` (new, ~1-2 s, world-free): look grammar on 10 crafted appearances + "nothing of her
  body but colours, hair, height, build"; looks at put/put_record/transfer/release/release_record/death, cached and read
  once; tile vs state (TILE_V2 both ways); g.sc within 1 mm for every slot of a generator-v2 hive's 96 devices at four
  turns (652 slots, worst 0.0005 m); spec v2 moved exactly; ax; I-3; pw per deck incl. deck 0; st published, fault/broken;
  16 places; the temperature band (38.3 stands in a 35.9-38.5 kind, 37.7 in the frame); consoles and hpart tiles; hold.k a
  slot via Devices.snap and hooks.snapshot; the records and runtime; stepped == dev_cradle.shown; session ends; cage_blame.
  Mutations (scratch `out/wp13/mut_fw2.py`): 11/11 framework rules removed turn it red (temp band, looks written, looks
  cleared, pw, st filter, hold.k, consoles, end_t 0, sc, spec transforms, cage_blame).
* `tests/test_hollow_saves.py` (new, ~12 s) on `tests/data/save_v1/`: 14 checks green (below).

### The M0 save (tests/data/save_v1/)
Made in a scratch worktree at 2ace123 (`git worktree add --detach`, removed after) by scratch
`out/wp13/mk_save/make_save_v1b.py`: App.new_world seed 4242, 2048, hollow "off"; `H.found_hive(nearest town,
Random(7), "harvest", "small")` (a v1 hive, prefilled: 19 captives); the player walked to its gate (its 16 held women
live); `med.mark = "scar"` on held woman n1451; `App.unload`. Trimmed (scratch `out/wp13/probe/trim.py`) to the files the
Hollow's restore reads: world, player, entities, displays, map, history, lore, hollow (that hive; its ship), touched
chunks, `npcs/_index.json` and the records of the hive's 31 people; dropped: towns/, economy, weather, explorers,
creatures, growth and every other person (24 MB -> 1.6 MB, 50 files). Loading the trimmed save with today's code reports
no error (scratch `probe/load_probe.py`). Earlier attempts (rolled hives: 24 MB, then 2 MB) are in out/wp13/mk_save.

## Acceptance (hrun; logs under runs/wp13/logs/)

Final, on HEAD 1f1b076 (chain `final`, 05:01-05:09 UTC, and the light runs at 05:01):

| command | result |
|---|---|
| `hrun wp13 light 120 tests/test_hollow_registry.py` (+ seeds 1 5 7 99 31337 earlier) | rc 0, 0 fails, 2 s (R-1, R-2, R-3, R-10, R-11, R-12) |
| `hrun wp13 light 300 tests/test_hollow_framework2.py` | rc 0, 0 fails, 2 s |
| `hrun wp13 heavy 2400 tests/test_hollow_saves.py` | rc 0, 0 fails, 10 s (14 checks) |
| `hrun wp13 light 300 tests/test_hollow_devices.py` (Node) | rc 0, 0 fails, 1 s |
| `hrun wp13 light 300 tests/test_hollow_captive_mind.py --no-world` | rc 0, 0 fails |
| `hrun wp13 heavy 2400 tests/test_hollow_safety.py` | rc 0, 0 fails, 71 s |
| `hrun wp13 heavy 2400 tests/test_hollow_body_devices.py` | rc 0, 0 fails, 27 s |
| `hrun wp13 heavy 2400 tests/test_hollow_work_devices.py` | rc 0, 0 fails, 22 s |
| `hrun wp13 heavy 2400 tests/test_hollow_holds.py` | rc 0, 0 fails, 51 s |
| `hrun wp13 heavy 2400 tests/test_hollow.py` | rc 0, 0 fails, 129 s |
| `hrun wp13 heavy 2400 tests/test_hollow_aliens.py` | rc 0, 0 fails, 132 s (this hash seed; see the residual note) |

Also green on HEAD (light): test_hollow_safety --unit, test_hollow_work_devices --unit, test_hollow_panel --unit,
test_hollow_economy, test_hollow_lines, test_hollow_words, test_hive_v1_pin, test_hollow_people --no-browser,
test_hollow_panel_math. Earlier: the WP-13 chain at b6fe828 (safety 77 s, body 33 s, work 28 s, holds 56 s, test_hollow
140 s green; aliens 4 fails in the residual sections at a random hash); test_hollow_aliens with PYTHONHASHSEED=2:
factory 76526d4 20 fails, fp/wp13 1.

owncheck (`--base 76526d4 --head fp/wp13 --allow runs/wp13/allow.txt`): CLEAN (60 files: 9 code/test files, 51 fixture
files). Worktree clean; no .pyc touched; every commit signed and attributed.

## Deviations from the plan (with reasons)
1. **chunk payloads do not carry `lk`/`g` yet (BLOCKED on a file outside the bundle).** `sentient/world/chunk.py`'s
   `hdev_tile` (no package lists the file) copies a fixed field list into payloads, and test_hollow / test_hollow_safety
   demand payload == push == join field for field. `Devices.tile()` therefore keeps chunk.hdev_tile's fields;
   `Devices.state()` is the whole tile v2; `devices.TILE_V2` puts `lk`/`g` on every tile. Hand-off (2 hunks, one
   commit): `runs/wp13/handoff_chunk_hdev_tile.patch`. The machinery is complete and tested both ways.
2. **Looks cached lazily** (G-1 says "computed once when a woman is taken or prefilled and cached in sm["hl"]"): taking
   and the prefill are `manager.mark_taken` / `manager._prefill` (manager.py: WP-14 -> WP-21 -> WP-30, not this bundle).
   devices.py caches at the first put (her live appearance) or put_record (the record put_record loads anyway, once) and
   reads the cache after that; the manager's owner should also write `sm["hl"]` at taking and prefill
   (`devices.look_of(rec)`), and drop it when a woman leaves the hive's hands (a re-taking with other clothes).
3. **The cantor's v1 path reads gen-1 rules in every hive** (`exit_rules(kind, gen=1)`, `recovery_for(None, 1)` ...), as
   the plan writes, although generator-v2 hives exist since MG1 and run the same v1 path until WP-22's `alloc.exits`. The
   framework (`_let_out`) reads the hive's own generator (a v2 berth takes no `air`).
4. **`peal` and `wheel` are moved as points**, every other spec point as a cell (exactly as `a`, layout.md 8.1): the
   generator writes the carousel's wheel centre on the anchor's centre (48.5, 50.5) and its slot cells as centre + r - 0.5;
   the peal [4.5, -8, 30.0] is read the same way. D3.1 (carousel) and D3.4 (carillon) should confirm.
5. **The save fixture is trimmed** (1.6 MB of a 24 MB world): only what restoring the Hollow reads (see "The M0 save").
   A one-hive small world founded by `found_hive` instead of the "always" roll (3 large/medium hives).
6. **`hooks.py`** changed only by the cage_blame hunk: `hold.k` a slot is written by `Devices.snap`, which
   `hooks.snapshot` already calls (tested through hooks.snapshot).
7. **`kspec/memory.py`** is not in the bundle's list (WP-03's note 1a): it holds WP-08's text already, and from_spec now
   makes the module follow it, so nothing can drift; R-2 is exact for it too.

## Notes for the verifier
* Mutations: `out/wp13/mut_r11.py` (5, R-11) and `out/wp13/mut_fw2.py` (11, framework rules) - run with hrun from the
  worktree root; both print CAUGHT/MISSED per mutation.
* The attribute dump `out/wp13/dump_attrs.py <root>` compares every registered kind before/after (run it at 76526d4 and
  at fp/wp13).
* test_hollow_aliens: the known residual reds (WP-23). Default hash: 4 fails (section 5's cradle order, section 8's
  "held again") in the WP-13 chain; with PYTHONHASHSEED=2 factory 76526d4 fails 20 checks and fp/wp13 1 (a Keeper fed
  the pen) - the suite swings with the hash seed; nothing here touches the castes' code.
* The save maker and the trim are scratch scripts (`out/wp13/mk_save/make_save_v1b.py`, `out/wp13/probe/trim.py`,
  `probe/load_probe.py`); to remake: a detached worktree at 2ace123, the maker from its root, trim to `h1` dropping
  `towns,economy.json,explorers.json,creatures.json,weather.json,growth.json`.

## Notes for the coordinator
* Apply `runs/wp13/handoff_chunk_hdev_tile.patch` (chunk.py + TILE_V2) at or after the merge - or route chunk.py to
  WP-21 (next devices.py owner); until then browsers get no lk/g (WP-18/19's stand-ins read them).
* Residues: WP-21 - `open_panel` measures from the anchor; a console needs the opened cell (CONTROLS 2.3); the session
  clock should set `end_t` at put/put_record and can use `devices.session_s`/`session_end`. WP-28 - `_let_out` v2 (same
  deck first, 24 m transfer limit, prio-3 orders) on top of `recovery_kinds`. WP-30/WP-14 - `sm["hl"]` at taking and
  prefill (deviation 2); `hive["consoles"]` keys "x,y,z" (G-15; `Devices.index_hive` reads both that and the plan's list).

## Repair round (Dec 19, after the second verifier's FAIL: 1 bug, 2 minor)

Worktree `.claude/worktrees/fp-wp13`, branch `fp/wp13`, from 1f1b076. Repair scratch: `runs/wp13/repair/` (the
verifier's probes and mutation scripts copied from `verify2/`, my own `mut_repair.py`, the chains and their `.out`);
logs `runs/wp13/logs/` (head), `runs/wp13-rm/logs/` (the merged tree), `runs/wp13-al/logs/` (the aliens comparison).

### Commits (4, all signed, both attribution lines)

| sha | subject |
|---|---|
| c9944fa | WP-20 repair: a freed place never keeps her look; a held woman's first touch writes hers |
| e835158 | test_hollow_framework2: the in-world look checks report each failure (no KeyError on an old record) |
| 88ba693 | test_hollow_saves: the old save's held women get their looks; an old record's st is shown whole |
| 2aecf38 | WP-13/WP-20 repair: the bundle's wired rules proved through their own paths (verifier finding 3) |

### Finding 1 (bug): a freed place kept, and published, the leaver's look - CONFIRMED, FIXED
* Confirmed on 1f1b076: `p1_ghost_look.py` - after `HollowManager._heal` (a dead woman; a record gone) and after a bare
  `occ` write the freed place kept her look and `state()["lk"]` published it (GHOSTS a_heal, a2_heal_gone,
  b_bare_occ_write); only `Devices.work` cleared it. On the merged tree `background.work_one` did the same.
* Root: the clear was attached to the release paths the builder edited, not to the one way out they all share. Fix
  (devices.py): `Devices._leftovers` - which `_let_go`, `release_record`, `put_record`'s move, `Devices.work`,
  `manager._heal` and `background.work_one` all call after freeing a place - takes the place's look off first, only if
  the place is free or still the leaver's (never another woman's); the four per-caller copies are gone (one rule).
  `state()` publishes `lk[i]` only where `occ[i]` is set, and clears a look a bare write left on a free place (the
  saved record too).
* Proof: on the pre-repair code plus the new framework2 the bare write, `_heal` (dead) and `_heal` (gone) checks FAIL; on
  head they pass. `p1_ghost_look.py` on head: GHOSTS []; on the merged tree (factory 683a3f2 + fp/wp13 2aecf38):
  `c_background_work_one` ghost False, GHOSTS []. framework2's new checks: a bare write; `_heal` for a dead and a vanished
  woman; put_record from one device to another; `_leftovers` for someone else leaves the occupant's look; the background
  cursor (runs where `background.work_one` exists - green on the merged tree, a printed skip on this branch). Mutations
  MR1 (no clear in `_leftovers`: 5 checks red), MR1b (clears whoever holds the place), MR2 (state() publishes/keeps a
  free place's look): CAUGHT.

### Finding 2 (minor): a woman already held when framework v2 arrives never got a look - CONFIRMED, FIXED (in the world)
* Confirmed on 1f1b076: `p6_inworld_look.py` - a hold_in woman with no look, 40 updates later: looks None, lk [None],
  sm.hl None; `p3_save_looks.py` on the M0 save: 16 held women in the world, 0 with a look.
* Fix (devices.py, `_update_held`'s first-touch block): her live look (`_look_live`, which also caches `sm["hl"]`) is
  written on her place when it is missing or differs (a stale cache: her clothes changed since), with a `touch` so the
  tile is pushed. The re-occupation path already wrote it (now proved, finding 3).
* Proof: framework2 - "her first touch ... writes her live look ... and caches it" and "... replaces a stale look" FAIL on
  the pre-repair code, pass on head; test_hollow_saves on the real M0 save - "every held woman of the old save in the
  world: her look on her place after her first touch" 0 of 16 (FAIL) on the pre-repair code, 16 of 16 on head, and "no
  free place shows a look". `p6`: NO LOOK False; `p3` style check now inside the suite. Mutations MR3 (no write at the
  first touch) and MR3b (a stale look kept): CAUGHT.
* Out of the world (not changed here, as the verifier proposed): an old save's held woman who never comes into the world
  keeps a null look until she is moved or activated - no record is read for it (G-1: "out-of-world puts load no
  record"). The manager's taking and prefill writing `sm["hl"]` (WP-30/WP-14, builder deviation 2) must also cover the
  held women of old saves (e.g. once at load, from their records) - in the hand-off below.

### Finding 3 (minor): rules the bundle wires were not proved by its own suites - CONFIRMED, FIXED
* Confirmed on 1f1b076 (`mut_v2.py`, `mut_v3.py`): MB1, MB4, MB6, MB7, MB9 MISSED - and MB5 (the let-out reading v1 rows
  in a v2 hive) MISSED in the verifier's own run though not listed; MB2, MB3, MB10 CAUGHT.
* New checks: framework2 geometry - a stand-in kind's bodies on its slot cells (304 bodies, 52 multi-place devices spread
  over their cells; MB1); held_update - `_update_held`'s sitting/working flags and the faint's anim for every v1 holding
  kind (loom, memory, echo sit; loom, dynamo work; berth, cradle rest; the rest collapse), factory stand-ins by posture in
  a v2 hive, and a v2 posture override read in the hive's own generator (MB4, MB4b); let_out_gen - v1 air to the berth
  with the cradle full, v2 air to the cradle else set down, v2 plasma to the berth (MB5); looks_written - put_record's
  move clears the old place (MB6 - its target line is gone, the clear lives in `_leftovers`: MB6r) and the re-occupation
  writes her look (MB7); test_hollow_registry gallery_rested - `gallery._rested` itself on 672 women at the show marks
  against its 76526d4 form, failing or fainted never shown (MB9).
* The verifier's "published keys only" note (test_hollow_saves, true by construction): replaced by "every key an old
  record keeps in st is one its row publishes, so the tile shows the record's st whole" (50 records) and a private key
  planted on a real old frame - hidden, read in both places, moved to proc on the first write, the frame's own proc kept.
* `mut_repair.py` (whole `main()` of framework2 and the registry suite per mutation): 13 of 13 CAUGHT - MB1, MB3, MB4,
  MB4b, MB5, MB6r, MB7, MB9, MR1, MR1b, MR2, MR3, MR3b. `mut_v3.py`: MB3, MB4, MB9 CAUGHT. `mut_v2.py` runs only the
  sections that existed at 1f1b076 (not held_update/let_out_gen) and asserts MB6's removed line, so it now stops at MB6
  by design. The builder's `mut_fw2.py` (11) and `mut_r11.py` (5): 16 of 16 CAUGHT (its unpatch turns `_look_slot` into a
  plain function after the G-1 mutations, which prints a TypeError in later runs of that scratch script; the verdicts
  stand).

### Acceptance and regressions (hrun, HEAD 2aecf38)
| command (hrun, from the worktree root) | result |
|---|---|
| `light 120 tests/test_hollow_registry.py` | rc 0, 0 fails, 2 s (now with gallery_rested; still under 3 s: 1.9 s) |
| `light 300 tests/test_hollow_framework2.py` | rc 0, 0 fails, 2 s (the new looks, geometry, held_update, let_out_gen checks) |
| `heavy 2400 tests/test_hollow_saves.py` | rc 0, 0 fails, 12 s (17 checks) |
| `heavy 2400 tests/test_hollow.py` | rc 0, 0 fails, 139 s |
| `heavy 2400 tests/test_hollow_safety.py` | rc 0, 0 fails, 64 s |
| `heavy 2400 tests/test_hollow_body_devices.py` | rc 0, 0 fails, 27 s |
| `heavy 2400 tests/test_hollow_work_devices.py` | rc 0, 0 fails, 22 s |
| `heavy 2400 tests/test_hollow_holds.py` | rc 0, 0 fails, 47 s |
| `heavy 2400 tests/test_hollow_creative.py` | rc 0, 0 fails, 120 s |
| `heavy 2400 tests/test_hollow_aliens.py` | rc 1, 3 fails, all in section 2 (a Keeper's cradle order: "she is in the cradle at the end", "the order is done with", "off the tether once put in" - the Keeper leads her to a fallback Memory Loom on the level below and never arrives), the known WP-23 residual: at PYTHONHASHSEED=1 head 2aecf38 fails the same 3, the branch base 76526d4 fails those 3 plus 2 more (section 5's sting, section 8's held again; 408 s), the factory tip 4ea8086 passed (1 sample); the verifier saw the suite swing at a fixed hash seed too. Head never fails a check base does not. Hash-seed 2 runs: see chain_al.out |
| `light 300 tests/test_hollow_captive_mind.py --no-world` | rc 0, 0 fails |
| `light 300 tests/test_hollow_devices.py` (Node) | rc 0, 0 fails |
| light extras: safety --unit, work_devices --unit, panel --unit, economy, lines, words, hive_v1_pin, people --no-browser, panel_math | all rc 0, 0 fails |
| `p5_day.py` (the verifier's: one game day of the v1 beat out of the world, base 76526d4 vs head, 4 doctrines) | identical end state for harvest, labor, archive, choir (~244 KB JSON each); no error reported |
| `p1_ghost_look.py`, `p6_inworld_look.py` (head) | GHOSTS []; a held woman with no look has one after her first touch |
| `mut_repair.py` / `mut_v3.py` / builder's `mut_fw2.py` + `mut_r11.py` | 13/13, 3/3, 16/16 CAUGHT |
| owncheck `--base 76526d4 --head fp/wp13 --allow runs/wp13/allow.txt` | CLEAN (60 files); worktree clean, no .pyc; 4 new commits signed with both attribution lines |

The merged tree (scratch worktree: factory 683a3f2 + fp/wp13 2aecf38, `git merge --no-commit --no-ff`, clean; fp/wp13 also
merges cleanly into the newer tip 4ea8086): registry, framework2 (its background-cursor check active and green), background
(WP-17), cantor2, economy, logistics (WP-15) - all rc 0 light; saves (74 s), test_hollow (381 s), safety (260 s) - rc 0, 0
fails (slow under a shared machine). `p1_ghost_look.py` on it: `background.work_one` leaves no look (GHOSTS []).

### Notes for the coordinator (repair round)
* Hand-off for WP-30/WP-14 (manager.py): write `sm["hl"]` at taking and prefill AND for the held women of an old save
  (at load, from their records, once) - today an old save's woman held out of the world shows a null look on the tile
  until she is moved or comes into the world (where her first touch now writes it).
* Observation, not changed (kindspec.py is WP-03 -> WP-28's): the registry's rule DSL reads a non-finite or non-numeric
  med value (NaN, inf, True, a string, a list) as missing, so `rested()` treats it as fit; v1's gallery._rested failed
  closed on most of them (float() raised or compared False). Only corrupt data reaches it; the gallery check covers the
  valid domain (numbers, 0, None, False) like the registry's other parity checks.
* Unchanged from the build: the chunk hand-off (`runs/wp13/handoff_chunk_hdev_tile.patch`) is still needed before any
  browser sees lk/g; fp/wp13 merges cleanly into the factory tip 4ea8086 (`git merge-tree`).
