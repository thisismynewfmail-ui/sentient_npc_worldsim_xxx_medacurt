# WP-05 Economy core, the v2 beat, the stand-in hive, the twin harness - report

## Repair round 1 (after the verification: FAIL, 10 findings) - `fp/wp05` @ `365907b`

The verdict (`runs/wp05/verdict.md`) found five MUST, two SHOULD, two minor and one NIT. Each was first reproduced on
`a34f1d5` with the verifier's own probe (logs `runs/wp05/logs/0220*`-`0222*`), then fixed at its root on `fp/wp05`
(11 commits on top of the builder's 14, every one signed - a `gpgsig` header on each - and ending with exactly the two
attribution lines), then proved: the same probe passes (logs `0251*`), a suite check that the old code fails, and a
mutation of the new rule that turns the suite red (`runs/wp05/repair/mutate2.py`, `repair/mutations2.txt`: 27 of 27).
The builder's report as it stood is kept at `runs/wp05/repair/report_builder_a34f1d5.md`; the sections below it are
updated where the repair changed them.

| # | finding (verifier) | confirmed? (evidence on a34f1d5) | fix (commit) | proof |
|---|---|---|---|---|
| 1 | MUST - hivetwin never reports a death | yes: `probe_twin_death.py` - both deaths MISSED (the beat drops a dead woman from `hive["captives"]`, `compare` skipped her, `worst` kept no `alive`) | `28a6ab4` - the window keeps its roster (taken before the lever; every woman held at any beat); `harm(H, hive, ids)` reports each of them, held or not: `alive` (index, body) and `out` (None held; `was_taken.why`; `"gone"`); `worst.alive` sticky; `compare` over every woman either run saw - dead, or gone with no way out, is `(nid, "alive", True, False)`; one who got away is not compared at the end | self-test + 4 levers: a death out of the world (index as `npcs._death` writes it), in the world, a woman taken off the roster with no way out (all caught), one freed and gone (not); seeds 1, 2, 3, 5, 9, 31 pass; the probe: both CAUGHT; mutations R1-R3 red |
| 2 | MUST - a power maker's sabotage tags only its own deck | yes: `probe_f1_tags.py` - tags `['deck:3']`; decks 1 and 2 care-critical (release) while the stop stood; after the restart a dark deck untagged | `bb88c7b` - `_power_touch`: a power maker stopped/jammed/broken, a trunk line (power, brine, charge) zeroed, a grounded nerve under a crowned power maker, lumen looted -> `deck:1..3` + `line:power`, each deck entry with its `band` at the effect; it stands while that deck is below that band (dark: until lit - a black start, the climb, the trunk) | suite `sec_f1_power`: every deck tagged with its band, 30 gh of starvation never care-critical, after the restart the decks stay tagged until back at FULL then lapse; the probe: `ok A`, B `None`; mutations R4, R5 red |
| 3 | MUST - a later effect erases an earlier one's window | yes: `probe_tag_merge.py` - after a Dynamo jam and a loom lockout on deck 3, 3 gh on with the wheel still jammed `tagged(deck:3)` is None | `bb88c7b` - `eco["sab"][what]` keeps the merged record the readers know (`until, by, dev, eff, t`) plus `of`: every effect behind it, each with its own window (`lvl`, `band`); `_refresh_tags` re-reads each effect (device still down, a hold it left still on - holds now carry `src`/`eff` -, a stock or refilled line not back, the shift still cut, the false sum not flown) and extends past the next beat; the tag lives while any effect does | E9: `line:pneuma` stands behind `['stop', 'line_zero:pneuma:2']`; 30 gh on exactly the tags whose effect stands remain, and lapse once undone; `sec_f1_power`'s jam + lockout case; the probe: deck 3 tagged by the jam; mutations R6, R7, R17 red |
| 4 | MUST - the dark-deck move puts healthy women in Hush Cradles first | yes: `probe_dark_dest.py` - berth -> cradle, hush 0 -> 0.104 with berths free on deck 2; the suite enshrined `['cradle@2', 'cradle@2', 'berth@3']` | `e3e3a42` - `_dest_kinds`: a failing woman to the recovery kinds treating what fails her; else the kind she is in when it is a ward or recovery kind (a berth to a berth, a cradle to a cradle); then the wards proper (stores); never a recovery kind she neither needs nor is in; the failing first, then the held, the care kinds last | suite D3: the healthy berth women in lit berths (hush 0), a failing woman the frame set down in a cradle, the frame's other woman in a lit pen once no ward is left, the woman in the world ordered to a berth; the probe: berth -> berth, no twin differences; mutation R8 red |
| 5 | MUST - `_comfort()` reads production heat as care | yes: `probe_comfort.py` - the Orrery's and Bellows' heat booked as care, 0.3 cells of the reserve spent on their "lamps" | `ee6d486` - `COMFORT_KINDS` (2.6 + R2's "comfort" column: shelfward, orchard, somnarium, consoler, lavage, cradle, vigil); any other heat weight is a working kind's | suite D3: cold halls, cells exactly at the reserve: care per deck `[0.01, 0, 0]`, 0.200 cells spent (the berth's care), the reserve the berth's alone; the probe: orrery/bellows not comfort; mutation R9 red |
| 6 | SHOULD - WANTS shift keeps shed-4 kinds out of RELEASE | yes: `probe_wants_release.py` - a labor hive's shed-4 WANTS kind held its women for all 6 beats | `4893562` - RELEASE by the kind's own shed (<= 4); the doctrine only orders the band (WANTS last within it); SHED keeps "plus the doctrine's adjustment" | suite E2: a labor hive lets go the frame (3), the shed-4 kind nobody wants, then the labour line; the probe: both doctrines let go; mutation R10 red |
| 7 | SHOULD - the tool cannot read build_hive2's plan | yes: `regen_plan.py` on factory-gen - `TypeError: keys must be str ... not tuple` | `6d558a8` - `hollowstand.trim_plan` (the fixture's 28 `PLAN_KEYS`, plain JSON: str keys, lists, sorted sets); `plan_for(..., G=)` uses it | suite `sec_plan`: a build_hive2-shaped plan (tuple-keyed columns, tiles, rooms, a set, a grid) converts and grows the fixture's hive; `repair/probe_plan_real.py` read-only on factory-gen's real `build_hive2`: small labour, medium harvest, large choir all convert (121/190/236 devices), the small labour plan = the fixture's keys and devices; mutation R11 red |
| 8 | minor - `needs()`'s day six hours off | yes: `hour = (t / 50) % 24` vs `sim/clock.py`'s `t / 1200 + 0.25` | `6adae14` - `DAY0_H = 6`: `(t / GAME_HOUR + 6) % 24` | suite: the torque need against `Clock(t).hour` at 8 times over two days; mutation R12 red |
| 9 | minor - effect windows and undo paths of 3.9 | yes, by reading (each bullet) | code `bb88c7b`, suite `0ef1ea8`: `shift_cut` records its device, its tag stands while the cut does, `resume(dev, hive=)` restarts it (and lifts a Ganglion's `nerve_zero`); `line_zero` on a refilled line (sap, pneuma, water, charge, brine, mainspring) tags until it is back (`lvl`); `@deck` holds off the device's share to one deck (sabotage's new `arg` names it) until `mend`; `mainspring@dev` empties `st.w` and holds it until `mend`; water never under the drinking reserve; `mend` lifts every line hold the device left | suite `sec_windows`: the Murmur's cut vein (deck 1's calm 0.40 -> 0.01, decks 2 and 3 kept, back after mend), the bled pawl (st.w 0.8 -> 0, held, winds after mend), pneuma emptied and tagged until refilled, water held at 9.0 of 60 (the reserve), no debt, refilled after, shift cut tagged 60 gh and lifted only by `resume(..., hive=)`, a Ganglion restart lifting its grounding; mutations R13-R17 red |
| 10 | NIT - E10's table drops three eats | 2 of 3: the carousel's power and the throatway's idle power, yes; the thorn's water **no** - the errata (row 98, audit B2: the Thorn fans air, no water draw; named for WP-05) overrides 2.3 there | `a076d4a` - power added to both rows; a comment cites the errata for the thorn; the same errata row takes `thorn` out of `WATER_ORDER` (the builder had kept its place) | E10 unchanged in outcome (all OK) |

Also, from the verifier's notes for the coordinator: **`refuse_inside`** now refuses an `--out` in any git work tree (a
`.git` on the way up: the main checkout, a worktree), not only the tool's own checkout (`0c5be14`; suite check; run from
this worktree with `--out` in the main checkout the tool exits 2 and creates nothing; mutation R18 red). `365907b`
makes the F1 power check fail cleanly (not with a TypeError) when its tags are missing, as the mutation run showed.

### Re-run after the repair (through hrun, logs in `runs/wp05/logs/0250*`-`0251*`)

| command | result |
|---|---|
| `hrun wp05 light 60 tests/test_hollow_economy.py` (twice) | rc 0, ALL OK, 112 checks (95 before), 1.5-1.6 s (< 3 s, checked by the suite); the two runs identical |
| `hrun wp05 light 120 tests/hivetwin.py --self-test` (+ `--seed 1 2 3 9 31`) | rc 0, ALL OK, 11 checks (7 before) every seed, ~1.5 s |
| `hrun wp05 light 120 tools/hollow_economy.py --size small --doctrine labor --days 1 --out .../out/wp05/eco` | rc 0, JSON + CSV in scratch |
| the tool, `--days 2 --dt 20 --seed 11`: steady, decline, surge, no_heart, sabotage:dynamo:jam:0.3, blackout:1, blackout:3 | rc 0, 0 errors each (the H2 gel spill and the blackouts' H5 are tuning targets short as before, Z1/WP-29) |
| the tool with `--size large` / with `--out` in the main checkout | rc 2, refused, nothing written |
| regressions: `test_hollow_words.py`, `test_hollow_registry.py`, `test_hollow_panel_math.py`, `test_hollow_lines.py`, `test_hollow_safety.py --unit` | rc 0 each |
| the verifier's probes (twin_death, f1_tags, tag_merge, dark_dest, comfort, wants_release, junk, reload, perf) | all pass as above; junk 0 problems; the record survives a JSON reload with its tags; settle 2.5-2.7 ms on 240 devices (5.6 ms at dtc 1200), as before |
| `runs/wp05/repair/mutate2.py` (heavy lane) | 27/27 caught: the builder's M1-M9 on the current code and R1-R18 (`repair/mutations2.txt`) |
| `owncheck.py --base 5444a31 --head fp/wp05` | CLEAN (11 files); no `.pyc`; worktree clean; `git merge-tree` merges cleanly into `factory` `feec39f` |
| the words scan over the new files (`verify/scan_words.py`) | only code attributes (`sex="f"`, the manager's `strip_record`), "dead ends", and the twin's own lever names ("a death ... is caught", the record's `"dead"` state) - no boundary text |

### What changed in the builder's sections below

* Deviation 7 (comfort from the row) is replaced: **comfort is the explicit set `COMFORT_KINDS`** (2.6 + R2), not "heat
  without `heat` in mult" - KindSpec has no comfort field; a row field (WP-03/WP-31) would replace the list.
* Deviation 8: RELEASE's order is by the kind's **own** shed, the doctrine's WANTS kinds last within the band.
* Deviation 12 (tag grammar and windows) is replaced: a tag keeps every effect behind it (`of`); windows are
  stop/jam/break while the device is down, a hold while it is on (time, or a Wright's service), a refilled line or a
  stock until back where the effect found it, the shift cut while it stands, a false sum until the mission flies, an
  effect on the trunk's power while each deck stays below its band; each then `TAG_MARGIN_H` (0.5 gh) more, measured
  past the next beat. Loot is tagged too (the stock it took; for lumen every deck).
* Deviation 15 (the API): `sabotage(..., arg=None)` (an `@deck` effect's deck), `resume(dev, by=None, hive=None)`,
  `tag(..., lvl=None, band=None)`; `tagged()`/`view()` return each tag's `of`.
* Deviation 16 (dark moves) is replaced: `_dest_kinds` as in finding 4.
* `WATER_ORDER` no longer names the Thorn (errata B2); `needs()` reads the clock's hour.
* `tests/hivetwin.py`'s `harm(H, hive, ids=())` and `status(H, hive, nid)`; its trace carries `roster`.

### Notes for the coordinator from the repair

* **WP-21/WP-23**: call `ECO.resume(dev, hive=hive)` (with the hive) from every restart/unjam path, so 3.9's restarts at
  the Ganglion and the Somnarium undo the ledger's part too; `ECO.mend(hive, dev)` from `service`. The Murmur's `cut`
  passes the vein's deck: `ECO.sabotage(H, hive, dev, "line_zero:calm@deck:0", by, now, arg=<deck 1..3>)`.
* **WP-22/WP-06**: a tag's `of` lists every effect behind it (`dev, eff, by, t, until`, `band` on deck tags of power
  effects, `lvl` on stocks and refilled lines); the F1(2) window of an effect is its entry's life. Deck tags of power
  effects last while the deck is below the band it had - a hive whose power never recovers stays the player's (the
  gentle side: normal gates, fallbacks first). Release verbs (`free` on the wheel) are not `ECO.sabotage`: their
  effect on power is the framework's to tag (WP-11/WP-21), if F1(1)'s "every effect a player's verb causes" is to
  cover them.
* **WP-03/WP-31**: a KindSpec `comfort` field would replace `economy.COMFORT_KINDS`.
* **Z1/WP-16** (pre-existing, not a finding): decks 1 and 2 relit "through the trunk" an hour after deck 3 stood lit get
  their bank set to 0.1 even when nothing generates (deviation 5's rule), so a hive with no generation and no cells
  cycles dark -> lit -> dark. The D3 moves still happen (each dark spell lasts an hour), but the energy comes from
  nowhere; a faithful version lets the trunk charge the dark deck's bank from real supply.
* **WP-29/Z1** (verifier's note, unchanged): the lumen cap (40 + 20 a String) is never checked against
  `care_reserve()`; the small fixture fits, a large hive may not.

---------------------------------------------------------------------------------------------------------------------

