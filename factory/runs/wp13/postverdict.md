# Post-verdict: WP-13 + WP-20 (FRAME bundle, I-C/I-D) re-verified on the trunk - FAIL (1 bug, 1 minor)

Re-verifier (not the builder, the first verifier or the repairer). Trunk `factory` at **3756b6c**: the bundle merged at
f5c259a (a clean automatic merge: its tree equals `git merge-tree ad2652b 2aecf38`), then the coordinator's integration
commit 5ae8ec6, the mainline merge acbfebd (adds `Devices.place_from_capsule`), econz e5e65e2 and wp15-r2 3756b6c.
Worktrees: `.claude/worktrees/rv-wp13` (detached at 3756b6c) and `.claude/worktrees/rv-wp13-base` (detached at 76526d4,
the bundle's base, for A/B) - both removed at the end. Probes and chains: `out/wp13-rv/probes/`, `out/wp13-rv/chain_*.sh`;
logs `runs/wp13-rv/logs/`; running notes `out/wp13-rv/notes.md`.

**In one paragraph.** The three findings of the first verdict are fixed at the root and hold on the trunk: no freeing
path leaves or publishes a look (all six, plus a bare write, plus devices of several places), a held woman's first touch
writes her look (the M0 save: 16 of 16), and the five unproved rules plus MB5 are now caught (13/13). The old save
migrates whole and survives a second and a third save and load with nothing lost. The wheel's walkers stand where g.sc
says on every real blueprint at every facing. No content boundary is weakened, no test is weaker, the file list holds.
Two things are new and wrong: (1) **junk in two fields WP-20 now reads crashes paths v1 tolerated** - a non-iterable
`hive["consoles"]` makes the whole world fail to load, and one non-numeric saved body frame stops that device's tiles and
cuts a join's device pushes from 41 to 14; (2) **the looks' slot index is unproved**: every looks check runs on a
one-place device, and five mutations that write, clear or fill the look on the wrong place of a device of several places
leave the bundle's suites green (the code itself is right today: 70 multi-place checks clean).

## The first verdict's findings

### Finding 1 (bug: a freed place kept and published the leaver's look) - FIXED at the root
* Root fix read in full (c9944fa): `Devices._leftovers` - which every way out calls after freeing a place (`_let_go`,
  `release_record`, `put_record`'s move, `Devices.work`, `manager._heal`, `background.work_one`) - clears the place's
  look first, only when the place is free or still the leaver's; the four per-caller clears are gone. `state()` publishes
  `lk[i]` only for an occupied place and clears a look a bare occ write left (in the record too).
* The first verifier's probe on the trunk: `p1_ghost_look.py` - GHOSTS [] for `_heal` (dead), `_heal` (record gone), a bare
  occ write, `background.work_one` (active on the trunk) and `Devices.work` (log `115119_30344_p1_ghost_look.log`).
* framework2's new checks run on the trunk, the background-cursor check active (not the branch's printed skip).
* Attacked from other sides: every way in and out of a **device of several places** (`pc_multislot.py`: the v1 dynamo's
  three places and a six-place stand-in in a v2 hive; put, put_record, a transfer between places of one device, release,
  release_record, `_heal` dead and gone, `Devices.work`, `background.work_one`, a bare write, put_record's move to another
  device, the first touch over stale looks, the index-cache fill per place): 70 checks, 0 bad - each woman's look on her
  own place only, the neighbours' untouched. Every occ write in `sentient/` audited (grep): the only writes outside
  `_leftovers`' callers are `manager.activate` (re-fills her own place; her first touch writes her look) and
  `_act_kept`'s fallback (cleared by the push its `touch(now=True)` makes). The save round trip (below): no free place
  shows a look in any of three sessions.

### Finding 2 (minor: a woman already held never got a look) - FIXED (in the world)
* Fix read: `_update_held`'s first-touch block writes her live look when missing or different (a stale cache), caches
  `sm["hl"]`, touches the device. It writes only on her own place (the block runs after the occ check).
* `p6_inworld_look.py` on the trunk: her look written at the first touch, cached (log `115120_30366_p6_inworld_look.log`).
  test_hollow_saves on the trunk: 16 of 16 held women of the M0 save with their look after the first touch.
* Judged on its merits: an old save's woman held **out of** the world keeps a null look until she is moved or comes into
  the world - G-1 caches the look "when a woman is taken or prefilled" (manager.py, WP-30/WP-14's), and the repair hands
  this on (repair report). Acceptable; the hand-off stands.

### Finding 3 (minor: wired rules not proved) - the listed rules FIXED; a further gap found (finding B below)
* `mut_repair.py` on the trunk: 13/13 CAUGHT (MB1, MB3, MB4, MB4b, MB5, MB6r, MB7, MB9, MR1, MR1b, MR2, MR3, MR3b);
  `mut_v3.py` 3/3; the builder's `mut_fw2.py` 11/11 and `mut_r11.py` 5/5 (logs `1204*_mut_*.log`).
* The new checks read: geometry on slot cells (304 bodies, 52 devices spread), held_update through `_update_held` (v1
  table, factory stand-ins by posture, a v2 posture override), let_out_gen, looks (put_record's move, re-occupation),
  `gallery._rested` at the show marks (672 women vs its 76526d4 form). The saves suite's by-construction check is replaced
  by a real one (an old record's st shown whole on 50 records; a planted private key hidden, read in both places, moved).
  No check was removed (1 replaced by a stronger one; 20 added).

## New findings

### A. BUG - junk in two fields framework v2 now reads crashes paths v1 tolerated (focus 1: "a junk or partial record never crashes the load")
* `Devices._consoles` (devices.py:1238-1256), called by `index_hive`, which `HollowManager.restore` runs **outside any
  try** (manager.py:368), iterates `hive["consoles"]` whenever it is not a dict: an int or a bool there raises
  `TypeError: 'int' object is not iterable` and the whole world fails to load.
* `Devices.geometry` (devices.py:1406-1452; computed on every `state()`/`tile()` of an old record, which has no `g`) does
  arithmetic on every saved `body` frame of length >= 4 without checking it: one non-numeric frame makes every tile of that
  device raise - every push (a release's `touch(now=True)` raises half-way through `_let_go`), the chunk hook, and a join's
  `send_states`, which aborts at that device and sends none of the devices after it.
* Evidence - `pb_junk_load.py` on the real M0 save (log `122235_13479_pb_junk_load.log`): the save as it is: loads, the
  join pushes 41 of 50 device states, 16 held, nothing reported; framework v2's own fields junk (looks a string / dict /
  ints / malformed, g a string, proc a list, p a string, locks an int, sab None, the index's hl junk): identical to the
  save as it is; one held device's `body[0] = ["x", 0, 0, 0]`: loads, but the join pushes **14 of 50** device states,
  `TypeError at devices.py:1418 in geometry` x4; `hive["consoles"] = 5`: **LOAD FAILED: 'int' object is not iterable**.
  `pb_junk_unit.py` at the base 76526d4: both cases clean (v1's tile read no body; index_hive read no consoles) - at the
  trunk both raise (logs `115923_1798_pb_junk_unit.log` base, `115902_1683_pb_junk_unit.log` trunk). The same three
  saves loaded whole at the base (`pb_junk_load_base.py`, log `123200_17427_pb_junk_load_base.log`): all three load, the
  join pushes 41 of 50, nothing reported - both breaks are new with WP-20.
* Only a corrupted or hand-edited save carries such values (no code path writes them), so the reach is narrow - but the
  load crash is total, and the coordinator's focus makes it binding.
* Fix (devices.py only): `_consoles` treats any `hive["consoles"]` that is neither a dict nor a list as empty; `geometry`
  skips a body frame that is not four finite numbers; framework2 (or test_hollow_saves) proves both with a planted junk
  value - the load, `index_hive`, `tile()` and `send_states` never raise and the other devices' states all go out.

### B. MINOR - the looks' slot index is unproved: every looks check runs on a one-place device (plan 4.2; extends finding 3)
* G-1 writes `dev["looks"][slot]`; the repair's own rule is "never another woman's" look. Every looks check in
  test_hollow_framework2 runs on one-place devices (frame, cradle, berth), and the repair's "never another woman's" check
  (MR1b) uses another nid on the **same** single place.
* Evidence - `mut_rv.py` (my in-memory mutations; framework2 and the registry suite run whole per mutation; log
  `120319_4157_mut_rv.log`), all **MISSED**: MX1 `_leftovers` clears place 0's look instead of the freed place's (on a
  device of several places: the leaver's look stays, a neighbour's is wiped); MX2 `state()` fills every place from place
  0's woman's cached look (another woman's look published); MX4 the first touch writes her look on place 0; MX5 `put()`
  writes it on place 0; MX6 `put_record` writes it on place 0. Also missed, lesser: MX7 `_look_slot` no longer grows a
  short looks list (a partial record's places get no look); MX3 the first touch writes without a push. CAUGHT for
  contrast: MX8 (background.work_one without `_leftovers`), MX9 (`_heal` without it), MX10/MX11 (the walkers' cells),
  MX13 (`release_record` without it). test_hollow_saves exercises one multi-place device (the M0 dynamo, places 0 and 1)
  only through the first touch, so at most MX4 could turn it red.
* The behaviour itself is right today (`pc_multislot.py`, 70 checks, 0 bad) - this is a missing proof, not a live bug.
  Factory kinds hold up to 16 places (OCC_MAX), so the slot index is where looks will break first.
* Fix (tests/test_hollow_framework2.py): on a device of several places (the v1 dynamo or a stand-in with 4-6 places),
  women in different places: put, put_record, a transfer between places and the first touch each write her look on her
  own place only; each way out of a middle place (release, release_record, `_heal` dead and gone, `Devices.work`,
  `background.work_one`, a bare write + state()) clears that place only; `state()`'s cache fill per place with a different
  hl per woman; a short looks list grown. MX1-MX7 must turn it red.

## The coordinator's focus
1. **The M0 save migrates whole** - `pa_roundtrip.py` (log `122219_13231_pa_roundtrip.log`): session 1 (load, join, 10 s):
   all 16 held women in the world, each with her live look on her place, no ghost; saved: occ, looks and end_t on disk,
   no runtime key in hollow.json, the index's hl saved for 16 of 16; session 2 **before any tick: 0 differences** over the
   16 (place, look, tile lk, hl, end_t, crown, med, body vitals); 10 s later only the devices' own work moved med and
   blood; nobody let go, no ghost; session 3 before any tick: 0 differences; nothing reported. Junk: see finding A (the
   framework v2 fields themselves are tolerated; consoles and a body frame are not). The fixture is unchanged since the
   build; all 16 held are adult women (youngest 19.0).
2. **Looks on every freeing path** - finding 1 above (framework releases, put_record's move, Devices.work, manager._heal,
   background.work_one, a bare write; one-place and multi-place devices): never kept, never another woman's.
3. **The wheel's walkers** - `pd_walkers.py` (log `121053_8140_pd_walkers.log`): 68 dynamo records from real blueprints
   (v1 hive_gen small/medium/large x harvest/labor; generator v2's deck-3 dynamos, same sizes and doctrines; every turn,
   facings 0-3 all seen), 204 places: the body frame and g.sc name exactly the blueprint's walker cells (its `walk` and its
   k='walker' anchors moved to the world), facing f; a live woman put in stands on the same cell (Dynamo.body_at with
   her); the browser's stand-in seat (standins.js V1_STANDINS.dynamo.seat) names the same cell at every facing; g.ax
   [0,-3,0] = devices.js's dynamo origin; the M0 save's dynamo record keeps its walk and its g.sc names it. The fallback
   (no walk cells) is used by no real blueprint and no saved record - only a fallback. (It is v1's, unchanged: its slot
   order runs the other way along the axle, +-0.9 m - irrelevant while it is never reached.)
   **What the browser receives, and when:** devices.TILE_V2 is False and chunk.hdev_tile keeps v1's fields, so **no message
   carries lk or g today** - not a chunk payload (client_tile -> hdev_tile), not a block edit or an hdev_state push
   (tile()), not a join (send_states -> tile()); `Devices.state()` is called only by tile(). The browser therefore draws the
   wheel's stand-ins at its own seat table (which matches the server, above) and every stand-in with the default look; a
   live walker stands where her snapshot says (body_at). The hand-off patch (runs/wp13/handoff_chunk_hdev_tile.patch)
   still applies cleanly to the trunk's chunk.py; with it and TILE_V2 every channel carries lk and g (checked in memory:
   payload copy == push tile on 2,940 real tiles). chunk.py still has no owner - route it.
4. **Tile v2 as the client reads it** - `pe_tile_client.py`: 2,940 device tiles (v2 plans small/medium/large x two
   doctrines x four turns, a v1 large hive x four turns) are JSON-clean; g.sc one entry a place of four finite numbers
   (devices.js seatOf), g.ax three finite numbers inside the browser's 64 m guard, lk one entry a place in parseLook's
   grammar, pw in [0, 1]. Deck power: pw is the deck bank (framework2: {0: 0.9, 1: 0.9, 2: 0.6, 3: 0.3}, deck 0 reads
   deck 1, 0 while off) and is in chunk.hdev_tile's fields, so browsers get it now (refreshed when the device is pushed,
   as v1's hive power was). Consoles: `Devices.at` resolves `hive["consoles"]` ("x,y,z" -> id, WP-14's format) and hpart
   tiles; no browser path reaches it yet (interact.use_block opens panels only for hollow_device-tagged blocks) - WP-21's
   residue, as the builder noted.
5. **Registry R-1/2/10/11 and cantor v1** - test_hollow_registry green at seeds 20261214, 1, 5, 7, 8, 99, 31337, 424242;
   `p2_v1_parity.py` 55 ok / 0 bad; `mut_r11.py` 5/5; the frozen `tests/fixtures/cantor_v1.py` `_stock/_staff/_rested/
   _free_dev` byte-identical to 76526d4's cantor.py (`_order` differs only in an absolute import); 1,400 v1 device records
   and tiles from Devices.make identical at 76526d4 and the trunk apart from the new keys (`p4_v1_records.py`). The
   coordinator's 5ae8ec6 change to R-11's prefill check is not a weakening: a prefill that never bands, or bands and marks,
   turns it red (`mut_band.py`).

## Mechanical gates
* 4/4 repair commits signed (gpgsig, ssh) with both attribution lines.
* owncheck `--base 76526d4 --head 2aecf38` CLEAN (60 files); the repair range `1f1b076..2aecf38` CLEAN (devices.py,
  test_hollow_framework2.py, test_hollow_registry.py, test_hollow_saves.py). After the merge, the package's files were
  changed only by 5ae8ec6 (the coordinator: R-11's prefill compare, checked above) and the mainline merge
  (`place_from_capsule`, which goes through put() and target_ok). Both worktrees stayed clean (no .pyc).

## Content boundaries
The repair adds no player-facing string (test text only: "a dead woman's place" for an index entry marked dead elsewhere).
Words suite green. put/put_record still refuse anyone under 18 and men (target_ok); the M0 save's held women are adult
women; nothing in the repair touches clothing, poses, bodies or player verbs.

## Suites (hrun, tag wp13-rv, trunk 3756b6c)
SUITES_TABLE

## Notes for the coordinator (no findings)
* Route chunk.py (hand-off patch ready, applies cleanly) - until then no browser sees lk or g (focus 3/4).
* manager.grow_device (WP-14's) calls `devices.index_hive` before it adds the grown device's consoles, so `by_console`
  misses them until the next load. Unreachable today (consoles exist only for factory kinds - lung, shelfward, carillon,
  inmost, throatway, censer - and only live kinds grow); the next manager.py owner should index after the consoles.
* A released woman keeps `sm["hl"]`; re-taken in other clothes, put_record shows the old look until her first touch in the
  world (builder's deviation 2: drop hl when she leaves the hive's hands - manager.py).
