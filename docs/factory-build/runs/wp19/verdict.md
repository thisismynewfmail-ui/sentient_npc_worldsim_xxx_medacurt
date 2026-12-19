# WP-19 verdict - People v2: looks, stand-ins, crowd, poses v2, carried holds, kicks

**FAIL** (2 boundary, 3 bug, 7 minor). Verifier on a fresh detached worktree of `fp/wp19` at `e1b3bea` (base `8214747`).
Probes, mutation runs and notes: `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19/verify/`. Logs:
`/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-v/logs/`. Pictures:
`/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp19-v/`.

## What is right (checked)

* 8 commits, every one signed (`gpgsig` 1 each) and ending with the attribution lines; owncheck against
  `runs/wp19/allow.txt` CLEAN (9 files); `git merge-tree` against the current `factory` tip (78fba66) is clean. The edit to
  `tests/test_hollow_ufo_client.py` (outside the section's file list) is covered by Appendix A (WP-19 -> WP-26).
* Re-run through `hrun wp19-v`: `test_hollow_standins.py` (light, ALL OK), `test_hollow_people.py --no-browser` (light)
  and full (browser, 0 failures), `test_hollow_ufo_client.py`, `test_hollow_devices.py`, `test_motion_client.py`,
  `test_placement.py`, `test_client_state.py`, `test_hollow_biomech.py`, `test_hollow_words.py`: all rc 0.
* People gallery `--only holds,cradle` re-rendered (hrun browser, console clean) and read: every hold clothed and neutral.
* Mutations caught by the suites: `fasc` back in KICKS; the flinch bending the knees; skin on the hips box; no garment
  darkening; a slot drawn twice; stand-ins on a hidden device; carried frame ignored; holdGroup not back to exact zeros;
  SEATS != SEAT_DEFS; KICK_S changed; the arc's fx not kicking; lookOfApp's hair table changed; an object made per figure
  per frame (heap check goes red).
* poses.js stays import-free; entities.js imports nothing from hollow/; the hub's chunk-tile decode matches world.js's
  tile keys and `game.on('chunk')` exists (Game extends Emitter; world.js emits it). lookOfApp equals WP-20's server
  `look_of_app` (fp/wp13). The v1 crown sockets (loom, wheel) give the same points as the base code. No boundary words in
  any added string; the test people are adults.
* Skirt residue: confirmed there is no pose-side lever (person.js `Skirt.update` reads only fwd/back/spread/shin/lie; a
  seated back hem is `by - rest` whatever the pose); `runs/wp19/wp26_person_skirt.diff` dry-runs clean on factory's
  person.js. Handing it to WP-26 is correct.

## Findings

1. **MUST (boundary) - the garment rule recolours three boxes of a garment and leaves the rest of it skin-toned, so the
   stand-in reads as briefs or a leotard over bare limbs.** `standins.js` `boxColours`: only boxes 3-5 get
   `farFromSkin(top/bot)`; the thighs (10, 11), the shins for BK 0/2 (12, 13) and the sleeves (6-9) keep the raw garment
   colour. Evidence: `verify/p1_garment.mjs` - skin `e2b896` in trousers `e0b694`: hips drawn `a1837c`, thighs and shins
   `e0b694` (6 from skin); a long dress of her skin tone: torso and hips darkened, arms and legs 5 from skin. Rendered:
   `out/wp19-v/sheet_front/v_sheet.png` (figures 1-3: a pale hip band over bare-looking legs; a dark leotard with bare arms
   and legs); the builder's own `out/wp19/gallery/standins_c.png` shows the same (6th figure). The suite checks boxes 3-5
   only (mutation: thighs in skin colour - survives). Fix: compute the drawn garment colours once (`top' =
   farFromSkin(top)`, `bot' = farFromSkin(bot)`) and use them for every box the table draws in TOP or BOT (sleeves above
   the split / whole arm per SL, thighs, shins for BK 0/2); extend section C: every garment-coloured box at least 96 from
   skin and equal to its torso/hips colour.

2. **MUST (boundary) - a quarter of the Echo's stand-ins wear the open-mouthed face, permanently, even in silence.**
   `boxColours` sets the head's face layer to `L.seed % 4`; `textures.js` `bioFace(k = 3)` is wide eyes and a filled
   ellipse at the mouth. Evidence: `verify/p4_echo_face.mjs` (echo stand-ins, seeds 1003 and 1007: face layer 3, one of
   them in `silence`), `verify/faces.png`, and the rendered echo in `out/wp19-v/sheet_front/v_sheet.png` (4th figure,
   seated, mouth open). decisions.md: the Echo has no open-mouth pose and her mouth moves only when she speaks; WP-09's live
   check ("never an open-mouthed face") has no crowd counterpart (mutation: face 3 for everyone - survives). The face also
   ignores the mode (a dreaming berth or a drifting cradle stand-in wide-eyed). Fix: pick the face from kind and mode -
   never layer 3 for the echo (closed-mouth layers only), the closed-eye layer 2 where the mode's lids are < 0.3; test
   every echo mode x many seeds for the head's face index.

3. **MUST (bug) - a woman slung behind an alien or lifted in a harrow-ship's beam vanishes beyond 32 m.** entities.js
   applies the crowd switch to every hold: `hub.crowdRadius(hold)` falls back to 28 for a hold with no device, so past 32 m
   `e._crowd` hides her model; the crowd only draws holds indexed by a device anchor (`_addOne` needs `hold.at`), and the
   sling and beam holds (`hooks.py` 307, 311) have none. Evidence: `verify/p6_sling.mjs` - near: both models visible; at 40
   m: both models hidden, 0 crowd figures; near again: visible. The base drew her at any distance; her tow rope (RANGE 48)
   now ends on a hidden model. Fix: switch to the crowd only for a hold whose device the crowd draws (e.g.
   `hub.crowdDraws(hold)`: a device record at `hold.at`), never for sling/beam; add a sling and a beam case at 40 m to
   section E.

4. **SHOULD (bug) - the registry's "drawn standing" fallback keeps whatever finite angles the broken pose wrote.**
   poses.js default branch: on a throw or a non-finite value only non-finite keys are zeroed, then `stand()` and `arms()`
   reset hips, knees, ankles and arms - spineX, chestX, headX/Y/Z and neckX stay. Evidence: `verify/p5_throw.mjs` - a pose
   that writes a forward lean then throws: spineX + chestX = -1.6 (G9's "bent over" limit is -0.75), headX 1.18, headY 1.0;
   the same after a NaN hipsY. The suite's broken poses write nothing finite first. Fix: reset every joint the pose may
   write (P_KEYS, wrL/wrR) to the neutral standing values in the broken branch; add a test pose that bends then throws.

5. **SHOULD (bug) - the v1 dynamo's tile-less stand-in seats mirror slots 0 and 2.** Every v1 hive gives the dynamo its
   walker cells (`hive_gen.py` 490-491) and `Devices.make` seats the walkers on them; `V1_STANDINS.dynamo.seat` follows
   `body_at`'s no-walk branch (slot 0 at +0.9 along `DIRS[(f+1)&3]`). Evidence: `verify/p2_dynamo_seats.py/.mjs` - 16 of
   24 seats (2 sizes x 4 rotations) off by 1.9 m; a hand-over from stand-in to live jumps 1.9 m and a slot-2 stand-in sits
   0.1 m from a live slot-0 woman. Section K calls `body_at` without `walk`, and pins the mirror (the walk-cell order makes
   it fail). WP-18's `KIND.dynamo.seats` has the same mirror; only WP-20's `g.sc` corrects it. Fix: slot s at (s - 1) m
   along `DIRS[(f + 3) & 3]`; test against `Devices.make` on a hive_gen blueprint; tell WP-18 about its seats.

6. **SHOULD (minor) - stand-ins on carried kinds never ride their device.** `_seatOf` places a stand-in once from
   `g.sc`/seats/v1 and never calls `slotFrame`; CLIENT 6.1/10.2 put carried kinds' occupants at `slotFrame` (the carousel
   turns, the boom swings, the floor runs, the capsule docks). No v1 kind is carried, but standins.js is WP-19's alone, so
   the D-wave packages cannot add it. Fix: when `kindDef(kind).carried && slotFrame`, place the figure by `slotFrame` at
   each pose step (as `carriedFrame` does for the live).

7. **SHOULD (minor, decision) - the crowd alone is over CLIENT 0.4's heap budget.** 290-306 B/frame for 120 figures
   (builder; deviation 1); my probe of the same floor without entities.js measured ~430 B/frame (median minus the
   measurement), a one-kind floor ~0; the sampling profiler puts it in holdPose's many-kind path (`verify/p3_heap.mjs`).
   The budget is 256 B/frame for all of `DeviceVisuals.update`; WP-18's #4 test with stand-ins posing will exceed it.
   Needs the coordinator's decision (a per-figure allowance in the budget, or a monomorphic per-kind pose path).

8. **SHOULD (minor) - test gaps.** Hysteresis is tested only coming from far (entering the crowd at R instead of R + 4
   survives); the v1 crown sockets are not pinned after the refactor (moving the loom socket survives); the G9 harness
   allows lying in every mode for any pose that lies in `doze` or `endure` (`lyingOk`), and reads nothing of the registry's
   documented `curl` (a curled registered pose that is not also lying fails G9); faces and limb colours untested (1, 2).

9. **NIT (minor)** - feed tubes and crown cables (RANGE 40 m) keep drawing to a live woman's hidden model (posed every 8th
   frame) while the crowd draws her beyond 32 m; hide them when `e._crowd` or hang them on `figureAt` points.

10. **NIT (minor)** - a live crowd figure at a loom or dynamo is always crowned (`|| spec.crowned`), even after her crown
    was taken off in a release; use `e.last.crown` for live occupants.

11. **NIT (minor)** - `hollow_capsule` routes only `launch`; integration 3.5's `dock` kick is never produced.

12. **NIT (minor)** - a crowd captive's speech bubble flickers between her crowd radius + 4 and 28 m (berth: 24-28 m):
    `_step` returns null 7 frames in 8 and an unplaced bubble is hidden.

## Re-verification after the fix

Findings 1-5 with their tests, then `test_hollow_standins.py`, `test_hollow_people.py` (browser), `test_hollow_ufo_client.py`
and a re-render of a crowd sheet with skin-toned garments and echo stand-ins.
