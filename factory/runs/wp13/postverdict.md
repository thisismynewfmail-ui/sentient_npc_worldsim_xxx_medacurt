# Post-verdict: WP-13 + WP-20 (FRAME bundle, I-C/I-D) re-verified on the trunk - FAIL (2 bugs, 2 minor)

Independent re-verifier (not the builder, the first verifier or the repairer), 2026-12-23. Trunk `factory` at **3756b6c**
(still its tip at the end): the bundle merged at f5c259a (a clean automatic merge: its tree is `git merge-tree`'s), then the
coordinator's integration commit 5ae8ec6, the mainline merges acbfebd / c17a569, econz e5e65e2 and wp15-r2 3756b6c.
Worktree `.claude/worktrees/rv-wp13` (detached, removed at the end); scratch exports, removed at the end too. My probes and
chains: `out/wp13-rv/r2/{attack,probes}/`, `out/wp13-rv/r2/chain_*.sh/.out`; logs `runs/wp13-rv/logs/`; notes
`out/wp13-rv/r2/notes.md`. A re-verifier before me was stopped by the usage limit; its probes, logs and draft
(`out/wp13-rv/r2/prev_postverdict.md`) were read and rerun, not trusted: one of its conclusions is wrong (finding 2 below).

**In one paragraph.** The three findings of the first verdict are fixed at the root and hold on the trunk: every path that
frees a place takes the leaver's look off it (and only hers), a held woman's first touch writes her look, and the wired
rules the verdict listed are each caught when broken. The old save migrates whole and comes through two more saves and
loads with nothing lost. The cantor on the registry equals the frozen v1 code on 60 more seeds. No functional check of any
acceptance suite is red on the trunk; the reds are time budgets on a machine at load 14 to 47. Four things are wrong:
(1) junk in two saved fields framework v2 now reads stops a load, a join or a rescue that v1 got through; (2) today's
browser draws the wheel's stand-ins of places 0 and 2 at each other's end of the axle, 1.9 m from the women the server
holds there (the files are WP-18's, whose second repair has it on its branch); (3) the looks are proved only on devices of
one place; (4) the repair moved a guard in the registry suite, so an error in one section now ends the whole run.

**Nothing was fixed or committed.** Proposals, each tried on a scratch copy of the trunk, are in
`/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2/fix/`: `1_junk_records.patch` (devices.py),
`2_handoff_whole.patch` (chunk.py, TILE_V2 and the two checks it turns), `3_tests_framework2.patch` (tests for findings 1
and 3), `4_registry_guard.patch`; `all.patch` is 1 + 3 + 4. All apply to 3756b6c; 1 and 3 apply to factory-next 1418ad4
too, where 4 is already in.

## The first verdict's findings

### Finding 1 (bug: a freed place kept and published the leaver's look) - FIXED at the root
* The fix (c9944fa, read whole): `Devices._leftovers`, which every way out calls after freeing a place, clears the place's
  look first, only when the place is free or still the leaver's; the per-caller clears are gone. `state()` publishes a look
  only for an occupied place and clears one a bare `occ` write left.
* The first verifier's probe on the trunk: `p1_ghost_look.py`: GHOSTS [] (log `085608_18004`): `_heal` (dead, record
  gone), a bare write, `background.work_one`, `Devices.work`.
* From sides the repairer did not test: devices of several places (`pc_multislot.py`: the wheel's 3, a stand-in's 6; put,
  put_record, transfer between places, release, release_record, `_heal`, work, the cursor, a bare write, the first touch
  over stale looks, the cache fill): 70 checks, 0 bad (`085611_18177`). Every write to `occ` in `sentient/` read: none
  goes round `_leftovers` except the manager's activation (her own place, her first touch writes) and `_act_kept`'s
  fallback (cleared by the push it makes).

### Finding 2 (minor: a woman already held never got a look) - FIXED in the world
* `_update_held`'s first touch writes her live look when it is missing or stale, on her own place, caches it and pushes.
  `p6_inworld_look.py`: written at the first touch (`085610_18101`); test_hollow_saves: 16 of 16 women of the M0 save.
* A woman of an old save held **out of** the world has no look until she is moved or comes in: handed to the manager's
  owners (WP-30/WP-14) in the repair report and the doc delta; reasonable, still open.

### Finding 3 (minor: wired rules not proved) - the listed rules FIXED (what is still unproved: finding 3 below)
* `mut_repair.py` 13/13 caught, each by a check of the rule itself (`085705_20553`); `mut_fw2.py` 11/11; `mut_r11.py` 5/5;
  `mut_band.py` 2/2 (the coordinator's later change to R-11's prefill check is no weakening).
* The saves suite's by-construction check is now a real one. test_hollow_framework2 is no matter of luck: 86 checks green
  on 12 seeds with 12 hash seeds (`093005_19564`).

## New findings

### 1. BUG - junk in saved fields framework v2 now reads stops a load, a join or a rescue v1 got through (focus 1)
* `Devices._consoles` (devices.py:1244) iterates `hive["consoles"]` whenever it is no dict. `index_hive` runs it outside any
  try in `HollowManager.restore` (manager.py:368), so a number or `true` there **fails the whole load** (a v1 hive;
  by reading also a v2 hive far from the player, whose map `_heal2` repairs only later).
* `Devices.geometry` (devices.py:1418) does arithmetic on the saved `body` frames unchecked, and every tile of a record
  without `g` - every v1 save's - computes it. One frame with a word or a None in it, or a `body` that is a number: that
  device never pushes; a join's `send_states` ends there and the devices after it are not sent; and **freeing the woman in
  it dies half way** (`_let_go`'s push): the place is empty, but she is not set down and stays `taken.stage "held"`.
* A frame that is None or short is skipped, so every later place's seat in `g.sc` moves up one (the wheel: 2 entries for 3
  places, `ax` 0.5 m off).
* Evidence. The real M0 save with the junk planted, loaded whole (`110129_6143`; the earlier re-verifier's `122235_13479`
  and `123200_17427` say the same):

  | planted | trunk 3756b6c | base 76526d4 | trunk + proposal |
  |---|---|---|---|
  | `consoles` = 5 | LOAD FAILED: 'int' object is not iterable | loads, 16 held | loads, 16 held |
  | one frame `["x",0,0,0]` | a join sends 14 devices, geometry raises 4 times | nothing reported | a join sends 41, nothing reported |

  (41 of the 50 devices are near enough to be sent; a join counts only chunks already in, so at this load some of my runs,
  the trunk's untouched save among them, sent 0. The earlier logs have 41 in each of those cases.)
  `attack/junk_release.py`: at the base she is set down, stage loose; on the trunk moved 0 m, stage held.
  `attack/fz_records.py`, 26,040 cases a tree (74 saved keys x 21 junk values x every path of a load and the first
  seconds): wherever else only the trunk raises, v1 breaks on the same junk too (`a`, `id`, a list as an `occ` entry: the
  load ends in both; `v`: v1's own tile raises), or it is WP-17's cursor, which the base has not; in 185 cases the trunk
  got better. `attack/fz_partial.py` (33 real records, every key missing, every list cut short; 9,289 cases): new only a
  None inside a frame (`091035_744`, `091212_8120`).
* Only a damaged or hand-edited save holds such values, but the coordinator's focus asks for exactly this.
* Fix: `fix/1_junk_records.patch`. `_consoles` takes a dict or a list and reads anything else as empty; `geometry` writes one
  entry for every place - a frame that is not four finite numbers gives the kind's own `body_at` (or null) - and never
  raises; `state()` looks the index up only for a string id. Its test, `junk_records` in `fix/3_tests_framework2.patch`
  (consoles, every place's frame, a join, a rescue), is red four times on the trunk's code and green with the patch. With
  the patch: the table above, test_hollow_saves rc 0, framework2 and devices rc 0. 

### 2. BUG (WP-18's files) - the browser draws the wheel's stand-ins at the wrong ends of the axle (focus 3)
* The server is right: every real Lumen Dynamo holds its walkers on the blueprint's walker cells and `g.sc` names them
  (`pd_walkers.py`: 68 records, 204 places, all facings, the fallback used 0 times, `085617_18540`).
* But no tile carries `g` yet (`TILE_V2` False; chunk.hdev_tile has no owner), so standins.js `_seatOf` takes
  `KIND.dynamo.seats` of devices.js, `[[-0.9,-3,0,0],[0,-3,0,0],[0.9,-3,0,0]]`: `body_at`'s fallback for a wheel without
  walker cells, which no real wheel uses. It wins over standins.js's own table, which is right. Places 0 and 2 are drawn
  1.90 m off, 0.10 m from where the other woman stands: with one walker live and the other not, two women stand in one
  spot.
* Evidence: `attack/wheel_client.py`, the browser's real hub, device manager and stand-ins in Node on those 68 wheels:
  today's tile: 136 of 204 places off, each by 1.90 m (`090205_1191`); a tile with `g`: 0 off; the other nine v1 holding
  kinds: 0 of 216 off. Both client suites miss it: test_hollow_factory_client's `server_geometry` builds the wheel without
  its walker cells, test_hollow_standins asks `standinSpec(kind, null)`.
* **Count it once**: WP-18's re-verifier found the same on its own, and WP-18's second repair has it on its branch
  (fp/wp18-r2, 08f028a: seats `[1,-3,0,0],[0,-3,0,0],[-1,-3,0,0]`, the suite on real blueprints). My probe on that branch at
  da18336: 0 of 204 off with today's tile, 0 with `g`, other kinds 0 of 216. The trunk has it until that branch is merged.
* The other half of the fix is this package's hand-off, and as handed over it is not whole: with
  `runs/wp13/handoff_chunk_hdev_tile.patch` two checks of this package's own suites go red, which its text does not say:
  test_hollow_framework2.py:156 (asserts `not TILE_V2`, and its second half sets TILE_V2 back to False) and
  test_hollow_saves.py:157 (the tile's key set) (`091158_6999`, `110129_6143`). `fix/2_handoff_whole.patch` is the hand-off
  with both turned: framework2 rc 0, saves rc 0 (`113853_20601`), wheel 0 of 204 off (`090811_21753`); devices, safety
  --unit, standins and words were green with the hand-off, factory_client and panel red only on their time budgets.
  test_hollow.py whole was not run with it.
* Optional, this package's file: the no-walk branch of `dev_basic.Dynamo.body_at` on the same cells, so the two can never
  disagree again.

### 3. MINOR - the looks are proved only on devices of one place (extends the first finding 3; plan 4.2)
* Every looks check in test_hollow_framework2 uses a frame, a cradle or a berth. Mutations that use the wrong place leave
  framework2 and the whole registry suite green (`attack/mut_rv2.py`, time budgets left out, `090451_8731`): `_leftovers`
  clears place 0, not the freed one; `state()` fills every place from place 0's woman; the first touch, `put`, `put_record`
  and the re-occupation each write place 0; a short list is never grown; the first touch and the re-occupation push
  nothing.
* The code is right today (70 checks, 0 bad, above); factory devices hold up to 16 women.
* Fix: `looks_places` in `fix/3_tests_framework2.patch`: the wheel's three places and a stand-in's six, a different woman in
  each, every way in and every way out of a middle place. Tried: all nine mutations turn it red (attack/mut_rv3.py), and it is green on 40 seeds.

### 4. MINOR - the repair took the guard off the registry suite's R-1/R-2/R-10 section
* 2aecf38 put `gallery_rested` between `@guarded` and `def r1_r2_r10()` (tests/test_hollow_registry.py:838-878):
  `gallery_rested` is guarded twice, `r1_r2_r10` not at all - the only section of the suite without it.
* Evidence: `attack/lost_guard.py` (a row without its class): on the trunk main() ends in a KeyError after 11 of 16
  sections - R-11, the accessors, the strings, the dump and the clean import never run and no summary is printed
  (`085849_24149`); at 1f1b076 the same error is one FAIL line and the other sections run (`085913_25020`).
* Fix: one `@guarded` over each of the two (`fix/4_registry_guard.patch`). factory-next has it already (3da8272, WP-31).

## The coordinator's focus
1. **The old save**: `pa_roundtrip.py` (`101626_12608`): session 1: all 16 held women in the world, each with her live look, no
   ghost; saved: places, looks and end_t on disk, no runtime key; loads 2 and 3 before their first tick: 0 differences over
   the 16 (place, look, tile, end_t, crown, med, body); after 10 s only the devices' own work; nobody let go, nothing
   reported. Junk and partial records: finding 1; framework v2's own fields (looks, g, proc, p, locks, sab, the index's hl)
   are tolerated.
2. **Looks on every freeing path**: never kept, never another woman's (above).
3. **The wheel**: the server and every tile with `g`: right. The trunk's browser today: finding 2.
4. **Tile v2, deck power, consoles**: `pe_tile_client.py`: 2,940 real tiles read by the client's rules, 0 bad
   (`085641_19612`). `attack/deck_power2.py`: 12 real v2 plans at four turns: every one of 8,964 devices publishes its own
   deck's bank (the surface deck 1's), 888 consoles lead to their device, junk or partial economy records never break a
   tile (`091615_1061`).
5. **Registry and cantor**: `attack/r11_many.py`: 60 more seeds (889 orders, 2,690 moves): 0 differences to the frozen v1
   code (`090632_13986`); `p2_v1_parity.py` 0 bad; the earlier `p4`: 1,400 v1 records as at the base.

## Mechanical gates and boundaries
* 4/4 repair commits signed, with both attribution lines. owncheck CLEAN: 76526d4..2aecf38 (60 files), 1f1b076..2aecf38
  (4 files). After the merge the package's files were changed only by 5ae8ec6 and the mainline's `place_from_capsule`,
  which goes through put() and its adult check. The worktree stayed clean.
* No content boundary is weakened: the repair adds no player-facing text; test_hollow_words is green; put and put_record
  still refuse anyone under 18.

## Suites (hrun, tag wp13-rv, trunk 3756b6c; my own runs)
| suite | class | result |
|---|---|---|
| test_hollow_saves / body_devices / work_devices | heavy | rc 0: 44 s / 129 s / 84 s |
| test_hollow_safety / holds | heavy | rc 0: 284 s / 304 s |
| test_hollow | heavy | rc 0, 1,123 s, 105 checks |
| test_hollow_aliens | heavy | rc 0, 1,243 s (its known hash-seed reds of WP-23 did not show) |
| test_hollow_framework2 | light | rc 0; 12 seeds x 12 hash seeds: 86 checks each, 0 fails |
| test_hollow_registry | light, timed x3 | rc 1 on its two wall-clock checks only (R-11 under 1.5 s, the suite under 3 s) |
| devices, captive_mind --no-world, safety --unit, work_devices --unit, panel --unit, lines, words, hive_v1_pin, people --no-browser, standins, logistics, econz | light | rc 0 each |
| economy, panel_math, factory_client, background, cantor2 | light, timed | rc 1 on time budgets only |

Load 14-20 for the light runs, 36-42 (4 cores) for the pinned ones. The condition of the red checks is CPU contention:
`attack/clock.py` (`090826_22896`) runs the registry suite three times at load 17: R-11 costs 1.4-1.9 s of CPU and
3.9-6.2 s of wall. At rest it takes 0.93 s and the suite 2.0 s; on this same commit the earlier re-verifier had rc 0 for all
of these on Dec 19. No functional check was red in any run of mine.

## Notes for the coordinator
* chunk.py still has no owner, and no branch carries the hand-off. Until it lands, no browser gets a look or a seat from
  the server.
* manager.py (WP-14's): `grow_device` runs `index_hive` before it adds the bud's consoles, and `_restore_step` heals a far
  hive's missing consoles after `index_hive` ran: those consoles lead nowhere until the next load
  (`attack/grow_console.py`). Not reachable today (no kind with a console is live); it will be with the first Throatway or
  Censer. Index after the consoles in both.
* A load still ends, as v1's did, on a device record without `id` or `a`, an `occ` entry that is a list or a dict
  (`attack/occ_heal.py`, the same at the base), or an index `taken` that is no dict: `index_hive` and `_heal` in `restore()`
  have no try of their own (manager.py).
* The time budgets in test_hollow_registry, economy, panel_math, factory_client, background and cantor2 go red on a busy
  machine with nothing wrong, in the pinned lanes too. Read their FAIL lines, or rerun when the load is below 4.
* A released woman keeps `sm["hl"]`: taken again in other clothes and put out of the world, she shows the old look until
  her first touch.
