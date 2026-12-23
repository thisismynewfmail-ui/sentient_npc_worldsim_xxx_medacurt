# WP-19 People v2 (looks, stand-ins, crowd, poses, carried holds, kicks) - post-merge re-verification: FAIL (1 boundary, 3 bug, 4 minor)

Independent re-verifier: I did not build, verify or repair this package. Checked in a worktree of my own at `factory` `3756b6c`
(still its tip at the end), 23 December 2026. Nothing in the repository was changed. Probes, logs and patches:
`/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/`. Pictures:
`/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp19-rv/`. Paths that begin with `runs/` or `out/` are relative to
`/tmp/claude-0/s/700943689241/scratchpad/factory/`, pictures (`real/...`) to the picture folder.

**Bottom line.** Eleven of the twelve first findings are fixed. Finding 5, the wheel, is not: the repair corrected this package's
table, but the merged game reads WP-18's, which has the same mistake. Beyond that, the memory loom's threads go into a woman's
head from about 1.60 m of height up (a content boundary), and the crowd and the new device manager do not fit together in two
places: women vanish at some hand-overs, and broken devices keep drawing whoever was in them. No suite runs the two parts
together, so nothing showed it. Every fault has a tried fix: seven small patches and one new test.

## 1. Mechanical gates

Merge `29d15fa` is exactly git's own merge. The 20 package commits are signed and attributed and touch only the nine allowed
files. After the merge the package's files changed in two places only (two sections of `test_hollow_standins.py`, and `deviceAt` in
`index.js`); neither weakens a check. I read all twelve repair commits in full.

## 2. The first verdict's findings, one by one

| # | first finding | re-run on the trunk | attacked from another side | verdict |
|---|---|---|---|---|
| 1 | BOUNDARY: skin-toned garments left limbs looking bare | first probe clean | 2,940 real outfits, half dyed in her skin tone, and 63,000 random looks: 0 faults; 12 outfits rendered live and as crowd | fixed |
| 2 | BOUNDARY: Echo stand-ins with an open mouth | first probe clean | 32,640 live and 630 crowd cases: 0. A pose with `shut: true` is not kept shut on the live model: new finding 5 | fixed |
| 3 | BUG: slung or beamed women vanish past 32 m | first probe clean | devices not built yet, far devices shown again, camera jumps: new finding 3 | fixed as reported |
| 4 | BUG: a broken pose leaves her bent | first probe clean | NaN, text and junk in every field, live and crowd: she stands | fixed |
| 5 | BUG: the wheel's stand-ins mirrored | right in the package's own table (36 seats) | the merged game on 14 hives: 28 of 42 off by 1.90 m: new finding 2 | **not fixed** |
| 6 | MINOR: stand-ins do not ride carried devices | mutation caught | real manager, 10 to 52 m, a slot frame that throws or gives NaN | fixed |
| 7 | MINOR: heap of the crowd | about 0 B a frame | 24,000 frames; the whole hub with 73 stand-ins: the crowd adds 0-4 B | fixed |
| 8 | MINOR: test gaps | 22 of 23 mutations caught, 1 declared | read for what they still cannot see: new finding 8 | fixed |
| 9 | MINOR: ropes to hidden models | mutation caught | real models, quick and slow trips past the radius | fixed |
| 10 | MINOR: crowd women always crowned | mutation caught | all ten kinds: on, off, on again, off while near | fixed |
| 11 | MINOR: no dock kick | mutations caught | reroute, sent twice, two trips, junk lengths, passenger gone | fixed |
| 12 | MINOR: flickering speech bubble | mutation caught | 48 of 48 frames from 18 to 27.8 m | fixed |

## 3. The coordinator's focus

1. **Boundaries on people.** I rendered the crowd and holds sheets again with the repairer's tools and read them, with sheets of my
   own: live beside crowd for nine kinds, twelve outfits, ten kicks in six holds. Every woman is clothed and every garment whole;
   poses and kicks are neutral; the Echo's mouth is shut; nothing is sexual. One boundary is broken, and it is not on these sheets:
   the loom's threads (finding 1).
2. **The hand-over with WP-18's manager.** Between model and crowd nobody moves (0 m, ten kinds, three heights) and nobody is drawn
   twice. But women vanish at some hand-overs (finding 3), and at the dynamo a stand-in stands inside the live woman, while a woman
   who changes from one to the other jumps 1.9 m (finding 2). With `g` in the tiles, as WP-20 prepared it, the wheel is right.
3. **Heap and boxing.** Fixed at the root: the crowd makes nothing per frame once it is warm.

## 4. New findings

1. **BOUNDARY - the memory loom's threads go into her head** (`web/js/hollow/tether.js:477-504`; audit D4, errata D-6). They hang
   from a fixed ring 1.62 m up, and a taller head stands through it. Settled, of 80 points along the ten threads:

   | her height (m) | 1.50 | 1.60 | 1.67 | 1.72 | 1.80 | 1.85 | 1.92 |
   |---|---|---|---|---|---|---|---|
   | points inside her head | 0 | 1 | 3 | 33 | 69 | 69 | 70 |
   | deepest (cm) | 0 | 0.3 | 1.2 | 2.0 | 5.6 | 7.4 | 11.7 |

   The package's comment and report say that they rest on her hair, and the first verifier believed it. WP-18's re-verdict has the
   same finding. Its patches 1 and 3 cure it: in my probe, 0 points at every height. Picture: `real/loom_heads.png`.
2. **BUG - the wheel's stand-ins are mirrored again** (`web/js/hollow/devices.js:1138`). Slots 0 and 2 change places, 1.90 m each.
   With one walker live, another woman's figure stands 0.10 m from her and the third place is empty. Picture: `real/dynamo.png`.
   WP-18's patch 2 cures it: 0 of 738 seats off.
3. **BUG - women vanish at the hand-over** (`standins.js:799`, with `devices.js:2886`). Her model is hidden for the crowd before the
   crowd can draw her: at a device not built yet (64 to 72 m, for as long as one stands there), for two frames when a far device is
   shown again, for one or two when the camera jumps. My patch 2 cures all 26 scenarios.
4. **BUG - broken and growing devices are never told to the crowd** (`devices.js:2886`). A figure stays in an emptied broken device; a
   woman still in it vanishes or is drawn twice. Harmless on `factory`, real on `factory-next` with WP-16's `growth._break`. It was
   handed on as "check at WP-18's merge" and not done. WP-18's patch 4 cures it.
5. **MINOR - `shut: true` is not kept on her own model** (`poses.js:423`, against its promise at line 230). Nothing on
   `factory` uses it yet; the Lung's author had to get round it by hand. My patch 4.
6. **MINOR - hair flickers through every crowd forehead** (`standins.js:228-229`, from CLIENT 4.2's table): two faces in one plane. My
   patch 5, and the design's table.
7. **MINOR - the crowd's shoes are under the ground** (`standins.js:238`, from the same table), 6 to 8.5 cm deep, so bare shins look
   like bare feet. The same patch, and the design's table.
8. **MINOR - no suite joins the real manager and the real crowd.** The new test does, and is red on the trunk for findings 2 to 7.

The evidence and the fix of each in full: `runs/wp19/postverdict.json`.

## 5. Suites and probes

| what | result |
|---|---|
| test_hollow_standins.py (trunk) | rc 0 |
| test_hollow_people.py, --no-browser and full with Chromium (trunk) | rc 0, rc 0; 0 failures |
| test_hollow_ufo_client.py, test_hollow_devices.py, test_hollow_factory_client.py (trunk) | rc 0 each |
| test_motion_client.py, test_placement.py, test_client_state.py, test_hollow_biomech.py, test_hollow_words.py (trunk) | rc 0 each |
| First verifier's probes (findings 1, 2, 3, 4, 5) | 1, 2, 3, 4 fixed; 5 right in the v1 table only (36 seats) |
| Repairer's 23 mutations | 22 caught, 1 missed (declared) |
| h1, h3: hand-over with the real manager, 26 scenarios | trunk: women drawn by nobody in all 26; with patch 2: none |
| h4, h11: seats and wheel, 14 hives | trunk: 28 of 42 wheel places off by 1.90 m, other kinds 0 of 696; with the seat patch 0 of 738 |
| h2: broken, dormant, growing devices | PENDING |
| h12: Memory Loom threads, 7 heights | trunk: up to 70 of 80 points in her head, 11.7 cm deep; with WP-18's patches 1 and 3: none |
| h5 hand-over jumps, h8 ropes, carried places and bubble, h10 life cycle, h13 crown and dock | all as wanted, but for finding 2's 1.9 m and finding 3's one frame on a camera jump |
| h9: heap of the whole hub, 71 devices, 73 stand-ins | crowd 0-4 B a frame once warm; the whole frame about 1 kB (not this package's, see notes) |
| a1 looks, a2 faces, a3/a6 shared planes, a4 NaN, h7 feet | looks, NaN and the Echo right; findings 5, 6 and 7 |
| Chromium sheets: crowd, holds, cradle, kinds, outfits, wheel, kicks, heads, loom | rendered with a clean console and read |
| NEW test_hollow_crowd_manager.py | PENDING |
| Suites on scratch copies with the patches | PENDING |

## 6. The fixes, all tried on scratch copies

| file | cures |
|---|---|
| `runs/wp18/rv/fix/1_boundary_filaments.patch`, `3_loom_entering.patch` | 1 |
| `runs/wp18/rv/fix/2_wheel_seats.patch` | 2 |
| `runs/wp19-rv/fix/2_drawn_by_nobody.patch` | 3 |
| `runs/wp18/rv/fix/4_broken_standins.patch` | 4 |
| `runs/wp19-rv/fix/4_shut_on_her_model.patch` | 5 |
| `runs/wp19-rv/fix/5_figure_boxes.patch` | 6, 7 |
| `runs/wp19-rv/fix/test_hollow_crowd_manager.py` | 8 |

They touch different lines and apply together. PENDING

## 7. Notes for the coordinator

* Until `TILE_V2` is on, every stand-in wears the same default look: no tile brings the looks (`runs/wp13/handoff_chunk_hdev_tile.patch`).
* The whole Hollow frame makes about 1 kB of heap, against CLIENT 0.4's 256 B. The crowd has no part in it: it is the berth's and the
  cradle's `frame` (`devices.js:279`, `1008`) and `_stopHums` (`ufo.js:735`), which runs every frame even with no ship.
* A berth stand-in is 4.4-4.8 cm off for women of 1.50 and 1.92 m; I-6 judges 1.70 m only, so this is within the contract.
* The crowd holds 256 figures. That is enough today (at most 74 places a hive), not for a large hive with every planned kind
  (303-331): it is first come, first served, so whoever comes last is not drawn. With patch 2 a live woman keeps her own model instead.
* A garment too near her skin colour is recoloured in the crowd only, so 15 to 45 % of outfits change one colour at the hand-over, and
  the crowd is lit green like the devices. Both are as designed.
* WP-27's shot of a cradle place "drawn neither live nor by the crowd" fits finding 3.
* `index.js` still sends a unit's hand to the middle of the device; the decision of 19 December gives that to WP-26.
* Limits: Node and headless Chromium on a machine at load 40 to 50. Nobody has looked at this in the running game.
