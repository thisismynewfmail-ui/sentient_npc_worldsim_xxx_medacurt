# WP-18 Renderer manager v2 - post-merge re-verification: FAIL (1 boundary, 2 bug, 4 minor)

Re-verifier (not the builder, verifier or repairer). Trunk `factory` at 3756b6c: it contains the merge 48f0ae0 of
fp/wp18 (tip 5af4673), the economy closer (e5e65e2), WP-15's post-merge fix and the Dec 19 decisions. Fresh detached
worktree `.claude/worktrees/rv-wp18` (removed at the end; nothing in it was changed). Suites through `hrun wp18-rv`, logs
in `runs/wp18-rv/logs/`; my probes and notes in `runs/wp18/rv/`, their output and pictures in `out/wp18-rv/`. Heights are
1.50-1.92 m throughout; "px" is a skin pixel (1/32 of her height: 4.7-6 cm); the suite's own tolerance is 0.6 px.

**Bottom line.** Seven of the first verdict's nine findings are fixed at the root. The picking seam is written, but not
exactly enough to be followed (finding 7). The Memory Loom, the first and gravest one, is only partly fixed: it is clear
of every woman sitting in it and leaving it, but when the game puts a woman in, its ring still passes through her head
(finding 3). The coordinator's question about the wheel has a clear answer: WP-19 is right, WP-18's seats are
mirrored, and today that puts two women in one place (finding 2). While checking the loom I found something worse that
is older than WP-18: the loom's ten contact filaments are drawn INTO her head (finding 1), against audit D4. The other
four findings are small. Every code fix below has a patch in `runs/wp18/rv/fix/`, tested on scratch copies; with all six
applied the package's suite is fully green, even on the busy machine. The extra test cases that findings 3, 4 and 6 ask
for are described, not written. Nothing in the repository was changed.

## 1. Mechanical gates

* The ten repair commits (90c3e0c .. 0bece4f, and the coordinator's 5af4673) read in full: no check weakened, no
  tolerance loosened. All carry a signature and the attribution lines. Merge 48f0ae0's tree is 5af4673's own tree.
* The package's files on the trunk are byte-identical to 5af4673. The only file outside the package's list is
  `tests/test_hollow_standins.py`, in the coordinator's own commit (doc_delta note 13).
* Words, comments and pictures of WP-18's own files: no content problem (clothed adult women, neutral poses, the cradle
  open). The boundary finding is in `tether.js`, which WP-18 did not touch.

## 2. The first verdict's findings, one by one

| # | first finding | re-run on the trunk | attacked from another side | verdict |
|---|---|---|---|---|
| 1 | BUG: the Memory Loom in her head | the first verifier's probes p2b-p2e and memprobe: clean (they put women at the seat already posed) | the real client path (`entities.js`, hub, `person.js`), 224 cases: settled 0 over 0.6 px, leaving 1 (0.65 px, one frame), **entering 222** | **not fixed for entering: finding 3** |
| 2 | BUG: N-5b origins | p6: the dynamo stands the same with and without g | g.ax of 68 real dynamos = KIND.origin; horizontal origins at 4 facings, alone and batched | fixed (test gap: finding 6) |
| 3 | BUG: KIND v2 contract | p3b: variants select geometry and batch, atOf is called | 13 hostile variants, 7 hostile atOf, 50 pushes without a needless rebuild, rows follow a changed g | fixed |
| 4 | MINOR: heap, and a test world hiding light | a world.js-like light: at most 251 B a frame (was 303) | 54 of 54 places give the same light as `lightAt`, without calling it | fixed; deviation 1 is sound, open for the closer |
| 5 | MINOR: the cradle's canopy | p7, p7b: rim 0.168 m or more from her nearest point | 224 live cases: bed at least 11.6 mm under her, rim 0.225 m over her | fixed |
| 6 | MINOR: picking has no caller | the seam is written (note 6, STATUS.md:200) | followed as written it never picks anything | not exact: finding 7 |
| 7 | MINOR: two merges in a frame | at most 1 costly merge a frame, 188 devices in 36 frames | mutants with a second merge are caught | fixed |
| 8 | MINOR: test fidelity | the bed is measured live against person.js's women; class limits as CLIENT 0.4 | a bed 2 cm higher, a pad that never gives: both caught | fixed |
| 9 | MINOR: doc_delta incomplete | the missing items are there | read line by line | fixed |

## 3. The coordinator's focus

1. **The wheel's walkers.** The server holds walkers 0, 1, 2 at local x 1, 0, -1 in all 68 dynamos of real blueprints
   (v1 and v2, 3 sizes, 2 doctrines, 4 turns). With g the client draws each walker exactly there. Before g arrives, which
   is always today (`TILE_V2 = False`), the stand-ins of slots 0 and 2 change places: finding 2. A LIVE woman is always
   drawn at her own place, near and far.
2. **The Memory Loom's clearance.** Settled: yes, in every mode, with 19 hairstyles and 120 stand-ins. Leaving: yes (one
   case 0.65 px for one frame). Entering: **no**, finding 3. And its filaments: **no**, finding 1.
3. **The heap protocol and the light.** Both hold. The 900 warm frames and V8 flags change when V8 optimises, not what is
   measured. The amendment of CLIENT 11.1 #4 still has to be made (STATUS.md:202).
4. **Picking.** The seam is written, but three things are missing from it: finding 7.

## 4. New findings

1. **BOUNDARY - the filaments go into her head** (`web/js/hollow/tether.js:482`; audit D4, errata D-6). They hang from the
   old fixed ring (1.62 m up, radius 0.30 m) while the ring WP-18 draws follows her head.
   Settled, of 80 thread points: 0 inside her head at 1.50 m, 7 at 1.60, 17 at 1.67, 45 at 1.72, 68 at 1.80, 70 at 1.85
   and 1.92 m, up to 2.15 px (13 cm) deep; the hung ends are 0.24-0.40 m off the ring. While she is put in, up to 3.64 px.
   `out/wp18-rv/shots/loom_trunk_close.png` shows glass stumps standing in her crown; `loom_fixed_close.png` shows the fix.
   The line is from Dec 13 (44f1afe), but WP-18's note 1 passes it on without saying that they enter her head, and
   nobody owns it. Note 1's recipe also turns `test_hollow_ufo_client.py` red and still lets a thread sag 0.36 px in.
   Patch 1 gives the exact version and the missing check (red on the trunk, green fixed).
2. **BUG - the wheel's seats are mirrored** (`devices.js:1138`): 1.90 m off for slots 0 and 2 without g. With a live woman
   in slot 0, slot 2's stand-in is drawn 0.1 m from her and the cell at x -1 stays empty. The test's `server_geometry()`
   leaves out the walker cells, so it cannot see it. Patch 2 changes both; either half alone turns the seat check red.
3. **BUG - the ring passes through her head as she is put in.** She slides up into the seat within 0.1 s, still standing,
   her head up to 2.15 m high, above the resting ring (2.04 m); the ring reaches for her at once.

   | height (m) | 1.50 | 1.60 | 1.67 | 1.72 | 1.80 | 1.85 | 1.92 | refill 1.50 -> 1.92 |
   |---|---|---|---|---|---|---|---|---|
   | trunk, worst px | 1.04 | 1.09 | 1.37 | 1.55 | 1.82 | 1.98 | 2.53 | 3.82 (20 frames) |
   | with patch 3 | -0.20 | -0.07 | -0.55 | -0.51 | -0.53 | -0.51 | 0.11 | -0.17 |

   Before the repair it was 3.8 px for 10-14 frames, so it is better, not cured. Patch 3 (KIND.memory only) follows her once
   she is drawn in the hold, never lets the ring drop below its place over her head, and rests it at 2.20 m.
4. **MINOR - a broken device keeps drawing its women** (`devices.js:2886` returns before the stand-ins are updated):
   emptied and broken together, berth, frame, memory and echo still show 1, the dynamo 3. Latent until WP-16. Patch 4.
5. **MINOR - the suite is red on a busy machine**: "frame() at most 0.05 ms a device" is a wall-clock mean. 17 of 23 runs on
   Dec 23, 16 of them for this alone. Patch 5 takes the lowest of ten windows: green twice at load 45, red for a slower
   frame().
6. **MINOR - two test gaps, the code is right**: a horizontal `origin` at the four facings, and a batched row that must move
   when g.ax or the facing changes. 24 mutations: 18 caught, 6 survive, these two matter.
7. **MINOR - the picking note cannot be followed as written**: `player.js` has `{ origin, dir }`, `pickDevice` reads
   `direction` and returns null silently; a device behind a wall is picked; `player.js` has no owner. Patch 6 accepts
   `dir`; the note must add: only when `!this.targetEnt && !(this.target && this.target.t < hit.dist)`.

Full evidence and fixes for each: `runs/wp18/postverdict.json`.

## 5. Suites

| suite | result |
|---|---|
| test_hollow_factory_client (timed lane, 3 runs) | rc 1 each: 58 ok, only finding 5's check; heap 224.1 B a frame |
| test_hollow_devices / standins / ufo_client | rc 0: 57 / 69 / 51 ok |
| test_hollow_panel_client / biomech / words | rc 0: 122 / 41 / 19 ok |
| test_hollow_people, full / test_hollow_shaders (browser) | rc 0: 122 / 14 ok |
| test_hud --no-browser | rc 0: 29 ok |
| test_hollow_registry (2 runs) | rc 1: only its own time limits on the busy machine; not WP-18's |
| all six patches together (scratch copy, load 45) | factory_client rc 0, 59 of 59, twice |

## 6. Notes for the coordinator

* **Order.** Every branch that contains WP-18, all device-wave branches included, still has these faults; the six patches
  apply cleanly to factory, factory-next 4bf2378, fp/integ, fp/clip and fp/wp25. Patches 1 and 3 belong together: patch 1
  alone clears every settled head, but while a 1.92 m woman is put in the threads still dip 1.5 px into it for 2 frames.
* **entities.js (WP-25's)** slides a woman through furniture on the way in and out. Lifted limp out of the loom towards v1's
  stand cell, her head passes the chair's side ribs by 1.5-3.7 px for 2-3 frames.
* **Wording**: the open cradle is still called a chrysalis in `dev_cradle.py:1`, `devpanel.js:37` and `textures.js:4383` on
  every branch, and `dev_cradle.py:27` still says "Cut her down". `docs/hollow.md`'s cradle and needle lines are already
  corrected on fp/docz.
* **dev_basic.py:134**: the dynamo's fallback without walker cells runs the other way along the axle, and CLIENT 6.34 repeats
  it. No real blueprint uses it.
* Cosmetic: at 2.20 m the resting ring still touches its own stalk by 9 mm (43 mm today). Below about 12 frames a second a
  hard struggle dips up to 23 mm into the cradle's bed.
* Limits: Node probes and headless Chromium on a machine at load 20-46. Nobody has looked at this in the running game.
