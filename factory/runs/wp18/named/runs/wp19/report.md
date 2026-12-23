# WP-19 People v2: looks, stand-ins, crowd, poses v2, carried holds, kicks (CLIENT, I-C) - builder report

Branch `fp/wp19` (worktree `.claude/worktrees/fp-wp19`), base `factory` @ `8214747`. Status: DONE - every acceptance
suite green, the people gallery's holds read, the crowd read through a scratch standins sheet (the gallery has none),
owncheck CLEAN (9 files), worktree clean, every commit signed.

Allow list: `runs/wp19/allow.txt` (the section's 8 files + `tests/test_hollow_ufo_client.py`, which Appendix A gives
WP-19 first, "WP-19 -> WP-26", and whose crown cables are in the acceptance).

## Commits (fp/wp19, oldest first; all signed)

| sha | subject |
|---|---|
| bbe75ba | poses.js v2: the pose registry, the v2 helpers, SEATS, KICKS, holdGroupMath; poses_all.js |
| 7cf6804 | The crowd: tile looks, one-draw stand-ins, the slot's one source; hub kicks, extras, carried frames; crown sockets |
| 837fa14 | test_hollow_standins (CLIENT 11.1 #9, #10); the crowd's frame made allocation-free |
| cafa5b8 | holdSpeedTo (no number returned in the crowd's frame); the heap measured against its own cost |
| dc071e0 | test_hollow_people: G9 over the registry with every kick, the jolt that never sags, the crowd agreement |
| 2c4572e | The crowd driven by the device manager's hook (device, hide, flush); garments 96 apart from skin |
| 17da37d | The figure's body accessor also takes CLIENT 6's point(joint, [x, y, z], out) |
| e1b3bea | entities.js imports nothing from hollow/ again: the hub answers for poses.js |

9 files, +2886 / -128.

## What was built (by CLIENT section)

* **4.1 looks** (`standins.js`): `LOOK_RE` (the grammar `a:SKIN:HAIR:HL:TOP:SL:BOT:BK:SHOE:H:B:SEED`), `parseLook(str,
  key)` (never throws; malformed -> the default woman seeded by her slot key; height clamped 140-200; one frozen look per
  string, 512-entry LRU), `lookString`, `lookOfApp(app, reg)` (CLIENT 4.1's table; equals the test's Python reference
  derivation for 240 generated women - the server's G-1 must give the same strings, see residue 3).
* **4.2-4.3 the figure and the crowd**: `Figure` (16 boxes + a crown box, 29 joint values eased like person.js, forward
  kinematics written out, `point(joint, [x,y,z] | x,y,z, out)` / `quat(joint, out)` - CLIENT 6's `B(s)`), `Crowd` (one
  `InstancedMesh` of a unit box, 256 figures x 17 boxes, bmat.js's `CROWD_VERT/FRAG`, per-instance colours and light,
  one draw), the garment rule (`boxColours`: torso, waist and hips always garment colours, at least `GARMENT_MIN` = 96
  apart from her skin, a skin-toned garment darkened or lightened away from it), the crowd LOD (posed every frame within
  16 m, every 2nd to 36 m, every 4th beyond; a manager's far cadence posed on each of its calls).
* **4.4 one source per slot** (`Standins`): live model (near and shown) / crowd figure from her live hold (far, or until
  her model has been drawn once) / stand-in from the tile (`lk`, `g.sc`, the kind's `seats`/`standin`, else the v1
  table `V1_STANDINS` = CLIENT 6.34's seats and modes, seats equal to the server's `body_at`); moods every 40-90 s
  staggered by seed (`standinMode`); hidden or unbuilt devices draw no stand-ins. Two drivers with the same rules: its
  own update over `hub.devices.devs` (today's manager) or WP-18's hook `devices.standins = {device, hide, flush}` (the
  hub wires it when the manager has the property: `_wireStandins`).
* **4.5 carried holds, extras, kicks** (`index.js`, `entities.js`): `hub.carriedFrame(hold, pos, rot)` (KIND
  `carried` + `slotFrame(D, dev, s, out)`), `hub.holdExtras(hold)` (`dev.hx[s]`), entities.js composes `e._hold`
  (snapshot fields win over extras; a kick and its age for 3 s), `hub.kick(id, name)` / `kickAt(pos, slot, name)` and
  the effects that kick (arc -> jolt, startle -> start, strike -> stutter, scream, heart shock -> beat, capsule ->
  launch, peal -> bell); `KICKS` has no `fasc` (audit E3); the jolt is `flinch` (eyes shut, the head turned a little
  away, the shoulders up) - never a sag. `hub.serviceTarget(tend, e, out)` (CLIENT 7.1), `hub.crowdRadius(hold)`,
  `hub.crownOf(hold)`, `hub.kindDef(kind)` (namespace import of devices.js: undefined until WP-18 exports it), tile
  `lk`/`g` kept by the hub from chunk payloads and device states (`tileLooks`, `tileGeom`). entities.js: the crowd flag
  with 4 m hysteresis, the held model visible only once posed (`_shown`), carried placement with the name tag.
  entities.js imports nothing from `hollow/` (the hub answers: `hub.KICKS`, `hub.KICK_S`, `hub.holdLying`) - the Node
  harnesses that load it flat (test_motion_client, test_placement) depend on that.
* **5.1-5.2, 5.4-5.5 poses v2** (`poses.js`, import-free): helpers (`gaze face stand seat seatLow arms restArms breathe
  breathHz floorSit lieBack recline walkLegs flinch kickEnv`), `SEATS` (= biomech.js `SEAT_DEFS`, checked), the `out`
  argument (nothing made per call), `holdLying`, `holdGroup`/`holdGroupMath`/`holdTurn`, `holdSpeed`/`holdSpeedTo`,
  `HOLD_KINDS` derived, the registry (`registerPose(name, {pose, head, recline, lying, speed, group, checks})`, refusing
  built-in, taken and malformed names; unknown holds dispatched to it; a throwing or non-finite pose drawn standing,
  recorded in `POSE_ERRORS`), `holdPhase(seed)` so a crowd figure and her model share rhythms. `poses_all.js` re-exports
  poses.js (WP-31 adds one import line per pose module).
* **tether.js**: crown sockets from `KIND.crown` (`hub.crownOf`: `{at, follow: 'x'|'z'|null, n, spread, slack,
  solids}`; v1 defaults for the loom and the wheel), the memory loom's "needles" now contact filaments resting on her
  hair (chain name `memory-filament`) as WP-08/WP-09's docs word them.

## Commands and results (all from the worktree root, via hrun)

Final runs at the final head (logs in `runs/wp19/logs/`):

| command | rc | result |
|---|---|---|
| `hrun wp19 light 300 tests/test_hollow_standins.py` | 0 | 51 checks ok, 0 failed, ALL OK in 1.9 s (045304) |
| `hrun wp19 light 400 tests/test_hollow_people.py --no-browser` | 0 | 0 failures (045308) |
| `hrun wp19 browser 900 tests/test_hollow_people.py` | 0 | 0 failures incl. the Chromium compiles (044758 at 17da37d; again at the final head e1b3bea: 045540, 6 s of its own) |
| `hrun wp19 light 300 tests/test_hollow_ufo_client.py` | 0 | all passed (045306) |
| `hrun wp19 light 300 tests/test_hollow_devices.py` | 0 | ALL OK, 58 ok (045307) |
| `hrun wp19 light 400 tests/test_motion_client.py` | 0 | (045251) - it FAILED from 7cf6804 to 17da37d (entities.js imported ./hollow/poses.js, which this harness does not stage; found at 04:51 when I ran the suites that load entities.js), fixed in e1b3bea |
| `hrun wp19 light 400 tests/test_placement.py` | 0 | (045252) - the same failure over the same commits and the same fix |
| `hrun wp19 light 400 tests/test_client_state.py` | 0 | (045304) |
| `hrun wp19 light 600 tests/test_hollow_biomech.py` | 0 | (045342; loads person.js -> poses.js v2) |
| `hrun wp19 light 600 tests/test_hollow_words.py` | 0 | (045421; notes are pre-existing: hollow.md:312, dev_berth.py:6, 3 stale allow entries of other packages) |
| `owncheck.py --base 8214747 --head fp/wp19 --allow runs/wp19/allow.txt` | 0 | CLEAN (9 files) |

Numbers that matter:

* parseLook: 2,000 fuzzed strings (seed 20261218; `FUZZ_SEED` env changes it): 669 well formed, 1,331 not, none threw.
* garment rule: 2,000 looks (top or bottom her very skin tone in 2 of 5): never her skin colour on torso/waist/hips;
  closest garment-to-skin distance 96 (`GARMENT_MIN` 96); the crowd's own colour buffers checked too; 120 frames of
  fever and drain change 0 colour values.
* one source per slot (#9): 0 violations over the phases nobody-live / live-before-look (crowd 30/30) / look came (live
  40/40, no frame without her) / far past R + 4 (crowd 40/40) / between R and R + 4 (crowd 40/40, hysteresis) / near
  (live 20/20) / left the snapshot (stand-in 30/30) / slot empty (nothing 20/20) / hidden deck, unbuilt device (none);
  R = 28 m for the frame; the dynamo's three slots likewise.
* managed mode (WP-18's hook): 0 violations, one crowd frame per manager frame (422/422), near posed 60/60 calls, far
  20/20 every-third calls, hide() drops at once, a broken device keeps its frozen stand-in for 200 frames, a device
  removed with hide() goes at once, one gone silently after 2 s.
* carried (#10): 0.00000 m and yaw 0 from the slot frame, the name tag with her; the device unbuilt -> the snapshot's
  place (0.0000 m).
* allocation: 600 frames of 120 figures of ten kinds: 0 THREE objects, 0 typed arrays; JS heap 290 bytes a frame median
  (291 mean) standalone, 306 (306) driven by the hook (half the floor far) - 2.4-2.6 bytes a figure a frame; a floor of
  one kind 0. One InstancedMesh (2,040 boxes drawn, 1 mesh in the scene); a crowd of cap 4 with 6 slots draws 4, no error.
* moods: 0 of 400 women changed sooner than 40 s; at most 7 of 400 change within the same half second; mix despair 59 /
  listen 31 / endure 310 (table 15 % / 10 % / rest); periods 40-89 s.
* seats: 56 v1 seats (all facings, slots, 3 berth heights) within 2 cm / 0.02 rad of the server's own `body_at`.
* G9 (people suite): the ten device poses x 32 modes + unknown x sg, sa in {0,1} x every kick at 7 ages + none x 7
  moments, the figure's turn included: 715,680 targets, none outside; the echo's own G9 3,456 poses, none outside, always
  seated; the jolt never sags; a `fasc` kick moves nothing; synthetic registered poses: 3 good inside, 3 bad caught (8,
  8, 6 targets); `SEATS` == `SEAT_DEFS`; holdGroup back to exact zeros `[0,0,0,0,0,0,None]`.
* crowd agreement: 48 cases (every v1 stand-in pose and mood at 1.52 / 1.67 / 1.86 m, 12 joints, measured after 90 of
  120 frames at 1/40 s): worst 0.0002 m (shoulderL) - within 2 cm.
* crown cables (ufo client): stair socket [17.1, 62.1, 10.5] followed along x, galley socket on the keel followed along
  z, none for a kind without a socket; 5 crown cables, 10 memory filaments, no needle.

## Pictures read

1. `tools/hollow_people_gallery.mjs --only holds,cradle --zoom 0.8` via `hrun wp19 browser` (rc 0, console clean),
   at 7cf6804+: `out/wp19/gallery/hollow_holds.png` (read in three parts, holds_part1-3.png) and hollow_cradle.png. Every
   hold kind in every row: berth (lying), frame (endure, struggle, sag - upright, wrists a little out), cocoon (arms
   crossed), loom (seated, forearms forward, crowned), memory (reclined, head back, eyes open), cradle (curled on her
   side, put upright after), organ, wheel (walking in place), maw (standing, arms a little out), echo (seated upright -
   the tool draws no bench under her, see residue 5), beam, sling, a `__proto__` mode (harmless). All clothed, torso/waist/
   hips in garments, neutral expressions and poses, nothing that reads as sexual, no gore. The people suite's own sheets
   are unchanged by WP-19 except the poses' numerics, which kept v1's values (G9 and the per-kind checks green).
2. The crowd: the gallery has no `standins` sheet, so a scratch tool (`out/wp19/tools/standins_sheet.mjs`, run with
   `hrun wp19 browser`, rc 0, no page errors) drew `out/wp19/gallery/standins.png` (read in three parts a/b/c):
   * each v1 stand-in kind as a pair, live model | crowd figure, posed by the same hold: berth, frame, cocoon, loom,
     memory, cradle, organ, wheel, maw, echo - the poses match pair by pair (limb directions, seated/lying/curled,
     crossed arms, the wheel's stride);
   * a row of varied looks: hair lengths 0-3, sleeves 0-2, trousers / knee / long bottoms, builds -3..3, 150-194 cm, and
     two women whose top or skirt is her own skin tone - drawn in garment colours clearly apart from her skin;
   * a hall at night, 40 stand-ins in frames, berths, looms, maws and organs: 2 draw calls for the whole frame (the
     floor and the crowd).
   Observation (not a defect I could confirm): in the sheet the crowd figures read brighter and flatter than the live
   models beside them. The sheet lights the live models with its own three.js lights and the crowd with bmat.js's
   world-light uniforms that it sets itself (full daylight); bmat.js's programs take sRGB colours straight, as every
   device material does. In the game both follow the world's light (the crowd shares the device manager's uniforms);
   WP-27's standins sheet should draw both under the game's light rig to judge the match by eye.

## Deviations (with reasons)

1. **Heap bound.** CLIENT 0.4 / 11.4 #4 budget 256 bytes a frame for the whole `DeviceVisuals.update`. The crowd alone,
   with 120 figures of ten kinds, measures 290 bytes a frame (306 driven by the hook) - about 2.4 bytes a figure a frame;
   a floor of one kind measures 0. The remainder is V8 polymorphism over the ten kinds' pose code (each kind's branch
   alone is allocation-free; profiled with the sampling heap profiler after removing every allocation it showed - boxed
   doubles at call boundaries, keyed loads of double fields, per-call closure contexts, megamorphic mode objects, three's
   update-range objects; 172 KB a frame at the first measurement). test_hollow_standins therefore bounds it per figure
   (median <= 4 bytes and mean <= 8 bytes a figure a frame, 0 THREE objects, 0 typed arrays). For 11.4 #4 (WP-18's test,
   demo occupancy ~20 figures) the crowd's share is ~50 bytes a frame.
2. **`tests/test_hollow_ufo_client.py`** edited although the section's Files list does not name it: Appendix A gives it
   to WP-19 first ("WP-19 -> WP-26") and the acceptance includes its crown cables.
3. **devices.js not touched (WP-18's, in flight).** The source rule lives in standins.js and runs either from the hub
   (today's manager) or from WP-18's hook (`devices.standins`, wired by the hub when present); the v1 kinds' stand-in
   seats and moods live in standins.js (`V1_STANDINS`, equal to the server's `body_at` and CLIENT 6.34), read only when
   the kind's own KIND v2 `seats`/`standin` are absent.
4. **Memory needles -> contact filaments** in tether.js (CLIENT 6.24/audit wording, as WP-08/WP-09's doc deltas).
5. **The skirt residue is not fixed in WP-19's files**: no pose-side lever exists (below); the exact person.js change is
   written for WP-26 and proved on a scratch copy.
6. **The people gallery's `standins` sheet** does not exist; a scratch tool was used (WP-27 to add the sheet).
7. **game.js keeps its own lying test** (game.js:581-584, WP-12's file in this phase); entities.js uses `holdLying`.
8. **Process note:** at 04:27 one light run of test_hollow_people.py without `--no-browser` ran its short Chromium part
   (64x64, ~2 s) outside the browser lock; afterwards people runs were `--no-browser` in light and full only via
   `hrun wp19 browser`.

## Residue for other packages

### 1. WP-26 (person.js): the long skirt's hem through the floor on low seats

Measured at 8214747 with person.js's own `Skirt` (scratch harness `out/wp19/skirt/hem.mjs`): on the transit car's seat
(0.11 m, knees up) a long skirt's back hem passes 12-22 cm through the floor (gown worst); on the echo's low bench (0.2
m) 5-13 cm. **No pose-side fix exists**: once seated (`fwd >= 1.4`) the back hem hangs `by - rest` below the hips
whatever the pose - a 24-pose sweep on the car seat left it 13-21 cm under the floor in every pose; the pose can only
move the front hem (`shin`). Raising the echo's seat (`ECHO_SEAT`) would break WP-09's sole checks for short women.

The change (`runs/wp19/wp26_person_skirt.diff`, applies to person.js at 8214747 - checked with `patch --dry-run`):

In `Skirt.update(a)`, after the rings are built and before `// write the quads`:
```js
    // the floor under her (a.floor: in the hips' frame, skin px - person.update passes her soles' plane): no ring passes
    // through it - what would hang below lies on it, the cloth carried out along the floor instead (front forward, back
    // behind), never through it
    if (Number.isFinite(a.floor)) {
      const fl = a.floor + 0.3;
      for (const R of rings) {
        if (R.y[0] < fl) { R.zf -= fl - R.y[0]; R.y[0] = fl; }
        if (R.y[1] < fl) { R.zb += fl - R.y[1]; R.y[1] = fl; }
      }
    }
```
In `update`, the skirts block, replacing `for (const sk of this.skirts) sk.update({ fwd, back, spread, shin, lie: c.lie });`:
```js
      // the floor she stands or sits over, in the hips' frame (skin px): her ankles' plane (where the feet-on-the-floor rule
      // and the seated poses put the floor) - a long hem rests on it, never through it
      const sole = (h, kn) => -B.thighLen * Math.cos(h) - B.shinLen * Math.cos(h + kn);
      const floor = c.lie > 0.5 ? null : Math.min(sole(c.hipLX, c.knL), sole(c.hipRX, c.knR));
      for (const sk of this.skirts) sk.update({ fwd, back, spread, shin, lie: c.lie, floor });
```
Proved on the scratch copy (same 24 poses x long skirt, gown, mini, pleated): the hem at least 1.6 cm above the ankles'
plane in every pose (before: down to 41 cm below it), at least 2 cm above the car's floor wherever her feet are on it
(3.6-5.8 cm), 1.4-1.7 cm above the floor on the echo's bench; standing and on a chair essentially unchanged; mini and
pleated skirts unchanged. A check WP-26 can add to test_hollow_people: for every seat in `SEATS` and every long bottom,
the lowest skirt vertex at or above the soles' plane minus 0.5 cm.

### 2. WP-18 (devices.js): the stand-ins hook and what the crowd reads

* The hub sets `devices.standins = hub.standins` when the manager has the property; the manager then calls
  `device(D, dev, f)` after a device's frame (f.dt0 the frame's time, f.dt the time since its last frame, f.cam),
  `hide(D, dev)` whenever hidden/freed/removed, `flush(D)` at the end of its frame; `D.frameN` identifies the frame.
* Today `_updateDev` returns before `device()` for broken and still-growing devices: their figures stay frozen (good),
  but a live woman who arrives at such a device beyond her crowd radius is drawn by nobody until it runs a frame again.
  Suggest calling `this.standins.device(this, dev, f)` on those frames too with `f.dt = 0` (her figure then holds
  still).
* `D._body(dev, s)` (CLIENT 6's `B(s)`): for a crowd figure use `hub.standins.figureAt(dev.key, s)` (`point(joint, [x,
  y, z], out)`, `quat(joint, out)`); a live model's points otherwise.
* Read from KIND v2 by WP-19 (via `hub.kindDef(kind)` = `devices.js` `kindDef`): `seats` (local [x, y, z, yaw] turned by
  the facing), `standin` ({pose, on, off, night, mix, crowned}), `lod.crowd`, `carried` + `slotFrame(D, dev, s, out)`
  (out.p a Vector3, out.yaw), `crown` ({at: [x, y, z] local, follow: 'x'|'z'|null, n, spread, slack, solids}),
  `service` (CLIENT 7.1); and from the record: `occ`, `lk`, `g` (`g.sc`), `hx` (per-slot extras), `see`, `vis.grp`,
  `pos`, `f`, `mid`, `st.on`, `pw`.

### 3. WP-20 (server, G-1): the tile looks

`lookOfApp` follows CLIENT 4.1's table; the server's derivation must give the same string as
`tests/test_hollow_standins.py`'s `reference_look` (its details where 4.1 is terse: top = the first of jacket /
outer_top / inner_top with a colour; sleeves from the template's `sleeve` / `sleeveless`; a dress, robe or gown, or a
floor/ankle/shin length, is the bottom (BK 1 for knee/thigh lengths, else 2); else the outer bottom (a long skirt 2,
other skirts 1, overalls 0, shorts {short, hot, mini, knee} 1, other trousers 0); else the inner bottom; H clamped
140-200; B = round(clamp((fat - 0.2) * 8 + build, -3, 3)); the seed = app.seed % 100000).

### 4. game.js (WP-12 in this phase)

`_nearestLooked` (game.js:581-584) keeps `hk === 'berth' || hk === 'cradle'`; use `holdLying` from poses.js (as
entities.js now does) so a registered lying pose (WP-31) is looked at lying.

### 5. WP-27 (galleries)

The people gallery needs a `standins` sheet (pairs live | crowd per kind, varied looks incl. skin-toned garments, a
crowd hall; under the game's light rig) and a bench under the echo.

### 6. WP-31 and WP-25

WP-31: one `import './pose_<key>.js';` per pose module in `poses_all.js`; a pose module registers through
`registerPose` and may carry `checks` (the people suite runs them). WP-25 (next owner of index.js / entities.js): the
hub's people calls and the composed hold are listed in doc_delta.md section 2.

## Notes for the verifier

* The crowd's two drivers share one code path (`_device` -> `_slots`, `_clearDev`, `_sweep`); section E of
  test_hollow_standins drives it as today's manager does, section M as WP-18's manager does (near, far every third,
  hidden, broken, removed, flush-only frames), section I measures the heap both ways.
* `KICKS` = start, jolt, launch, dock, stutter, sig, scream, tug, bell, beat (no `fasc`); `KICK_S` = 3 s.
* G9 runs over `HOLD_KINDS` at run time, so a registered pose module is swept as soon as it is imported by
  `poses_all.js`.
* Content: every figure clothed (garment rule checked over 2,000 looks and in the GPU buffers), adults only (heights
  140-200 cm; looks from adult appearances), neutral poses (G9), no pose that reads as sexual; tether.js's memory
  filaments rest on the hair (nothing pierces her).

## Repair round 1 (after the verifier's FAIL, verdict.md) - DONE

Two repairers on `fp/wp19`, one after the other: the first (Dec 18) confirmed findings 1-5 with the verifier's probes,
fixed 1, 2 and 10 (`3977148`) and was part-way through 3-5 when the owner paused the build (its edits saved as the WIP
`ffa9019`); the second (Dec 19, resumed) reviewed both commits, kept them (they were right), finished 3-5, fixed 6-12
and ran the acceptance. Every finding was confirmed before it was fixed, and every fix has a check that is red on the
code as it was before it (a scratch copy of the worktree with the old code put back: `out/wp19/repair/mutate_r.py` with
`muts_step1.py` .. `muts_step9.py`, run through `hrun wp19 light`; 23 mutations, 22 caught, the one partial regression noted under 7).

### Findings, what was done, and the proof

| # | kind | finding (verdict.md) | confirmed? | fixed in | proof (red before -> green after) |
|---|---|---|---|---|---|
| 1 | boundary | the garment rule moved only boxes 3-5: a skin-toned garment's sleeves, thighs and shins kept the raw colour (briefs or a leotard over bare limbs) | CONFIRMED (p1_garment.mjs) | `3977148` (first repairer; reviewed: right) | section C: every garment box is the garment's drawn colour, >= 96 from skin (31,816 parts over 2,000 looks) + the verifier's three outfits in the GPU buffers; red at e1b3bea; the crowd sheet re-rendered and read (below) |
| 2 | boundary | a quarter of the Echo's stand-ins wore the open-mouthed face (seed % 4), even in silence; faces ignored the mode | CONFIRMED (p4_echo_face.mjs) | `3977148` (reviewed: right) | section F: faceOf over every kind x 32 modes x lids, the echo never face 3, closed eyes under lids 0.42; the buffers through all 32 modes; a live echo captive drawn by the crowd; re-rendered and read |
| 3 | bug | a woman slung behind an alien or in a harrow-ship's beam vanished past 32 m (her model hidden for a crowd that cannot draw holds without a device) | CONFIRMED (code: hooks.py holds without `at`; entities.js hid any far hold) | WIP `ffa9019` (hub.crowdDraws; the crowd draws a live woman in the slot her snapshot names even before the tile lists her) + `f55d0d9` (completed: not at a device the manager v2 hides either - far tier, hidden deck, cutaway; a hide() hands her back to her model in the same frame) | section E: sling and beam near / 40 m / near, a lagging tile (muts_step1 F3a, F3b); section M: a hidden then shown far device, one figure every frame through both hand-overs (muts_step2 F3c, F3d) |
| 4 | bug | a registered pose that broke kept the finite values it wrote first (a forward bend past G9, a turned head) | CONFIRMED (p5_throw.mjs: spineX + chestX -1.6) | WIP `ffa9019` (reviewed: right - every joint back to neutral, the carriage and face reset, the mode head at the plain factor, the pose's turn off while broken: `poseBroken`) | test_hollow_people: poses that bend, turn the head and set the carriage, then throw / NaN a joint / NaN the carriage, drawn exactly as a pose that broke before writing anything, inside G9, no turn (muts_step1 F4, F4b) |
| 5 | bug | the v1 dynamo's tile-less stand-in seats mirrored slots 0 and 2 (body_at's no-walk branch; every generated dynamo has walker cells) | CONFIRMED (p2_rows.json); also checked on the v2 generator (factory's hive2/deck3.py: the same walk3 cells) | WIP `ffa9019` (slot s at (s - 1) m along DIRS[(f + 3) & 3], 3 m under the axle) + `5468432` (the test) | section K against Devices.make on hive_gen blueprints in every size and rotation (36 seats, all on walker cells; muts_step1 F5) |
| 6 | minor | a carried kind's stand-ins never rode their device (no slotFrame) | CONFIRMED (code) | `b6e4d04` | section G: a carried synthetic kind's stand-ins at their moving slot frames every pose step, 0.00000 m (muts_step3: 2.3 m off without) |
| 7 | minor (decision) | the crowd alone over CLIENT 0.4's 256 B/frame | CONFIRMED and ROOT-CAUSED - no decision needed | `db34ae7` | not polymorphism: a floor of any 6 kinds measured 0, of 7+ ~390-460 B/frame - each kind's case then falls under V8's minimum inlining frequency (15 %), and two helpers called with computed numbers in those cases (the loom's jerkOf, the wheel's fin(hold.sp) in holdSpeedTo) box them. Written out: the floor 434 -> 2 B/frame in a clean process (both drivers); section I now bounds the whole floor at 96 B/frame (16 and 66 measured in the suite after its other sections) instead of 4 B a figure; the old code red at 304 / 322 (muts_step9). The fin-only partial regression stays under the bound in the suite (measured on its own with the floor probe: +120 B/frame) |
| 8 | minor | test gaps: hysteresis only from far; v1 crown sockets unpinned; G9's lyingOk and no `curl`; faces and limb colours | CONFIRMED (the verifier's mutations m5, m10, m13, m14 missed; reading of sweep()) | `5468432` (hysteresis from near), `c4db084` (loom and dynamo sockets pinned to the base code's points), `4b3a03f` (G9 lying hold by hold; the registry's curl; also the missed m15: moods of one period offset by seed), `3977148` (faces, limbs) | muts_step1 F8, muts_step4 (3 socket mutations), muts_step6 (2 harness mutations), muts_step7 (m15: 56 of 60 together without the offset) |
| 9 | minor | feed tubes and crown cables drawn to a hidden, stale model while the crowd draws her | CONFIRMED (code) | `c4db084` (hidden while e._crowd, as out of range) | test_hollow_ufo_client: ropes hidden while the crowd draws her, back with her model (muts_step4 F9) |
| 10 | minor | a live crowd figure at a loom or dynamo always crowned | CONFIRMED (code) | `3977148` (reviewed: right) + `4e133b3` (its test, missing until now) | section K: a live loom woman at 40 m crowned with her snapshot's crown, bare-headed after (muts_step8) |
| 11 | minor | hollow_capsule routed only 'launch'; integration 3.5's 'dock' never produced | CONFIRMED (code) | `6042c6b` | section H: launch, a reroute (from: null) launching nothing and moving the arrival, dock dur s on (4..25 s clamp), junk dur docks nobody (muts_step5: 3 mutations) |
| 12 | minor | a crowd captive's speech bubble flickered between her crowd radius + 4 and 28 m | CONFIRMED (code: _step returned null 7 frames in 8) | `6042c6b` | section N: a speaking berth captive at 26 m, 48 of 48 frames with her bubble (6 of 48 before) |

### Commits of the repair (all signed, attribution lines on each)

| sha | what |
|---|---|
| `3977148` | (first repairer) garments drawn whole, faces from her state (findings 1, 2), live crown (10) |
| `ffa9019` | (first repairer's WIP, saved at the pause) crowdDraws, the lagging-tile slots, the broken-pose reset, the dynamo seats |
| `5468432` | the tests that prove the WIP: findings 3, 4, 5 and the hysteresis from near |
| `f55d0d9` | finding 3 completed: not at a device the manager hides; the same-frame hand-back |
| `b6e4d04` | finding 6: carried stand-ins ride their slot frames |
| `c4db084` | findings 9 and 8: ropes hidden with the hidden model; v1 crown sockets pinned |
| `6042c6b` | findings 11 and 12: the dock kick; the crowd captive's labels every frame |
| `4b3a03f` | finding 8: G9 lying per hold and the registry's curl; moods offset by seed |
| `4e133b3` | finding 10's test |
| `db34ae7` | finding 7: no number boxed in a rarely taken pose branch; heap bounds at the CLIENT budget |
| `5f7052f` | the hub's dispose lets go of pending capsule arrivals; its header names crowdDraws |
| `a452386` | test_hollow_people's docstring names the added checks |

### Acceptance and related suites (through hrun; logs in `runs/wp19/logs/`) - at `db34ae7`, and the light ones again at the final head `5f7052f` (its only change: the hub's dispose clears pending arrivals; standins 031602, ufo_client 031604, devices 031606, motion_client/placement/client_state/biomech/words 0317xx, people --no-browser 031722: all rc 0)

| command | rc | result |
|---|---|---|
| `hrun wp19 light 600 tests/test_hollow_standins.py` | 0 | 69 ok, 0 failed (030921): every check above, the heap at 16 B/frame standalone and 66 B/frame through the hook (bound 96) |
| `hrun wp19 browser 1500 tests/test_hollow_people.py` | 0 | 122 ok, 0 failures, the Chromium compiles included (031308); G9 over the registry 715,680 targets none outside, the echo's own G9, the crowd agreement (worst within 2 cm), holdGroup back to exact zeros, lying per hold and curl, the broken poses |
| `hrun wp19 light 400 tests/test_hollow_people.py --no-browser` | 0 | 120 ok (030944) |
| `hrun wp19 light 600 tests/test_hollow_ufo_client.py` | 0 | 51 ok (030923): crown cables incl. the pinned v1 sockets, ropes hidden for the crowd |
| `hrun wp19 light 600 tests/test_hollow_devices.py` | 0 | 57 ok (030924) |
| `hrun wp19 light 600 tests/test_motion_client.py`, `test_placement.py`, `test_client_state.py` | 0 | 27, 53, 15 ok (they load entities.js flat: it still imports nothing from hollow/) |
| `hrun wp19 light 600 tests/test_hollow_biomech.py` | 0 | 33 ok (loads person.js -> poses.js) |
| `hrun wp19 light 600 tests/test_hollow_words.py` | 0 | 19 ok |
| the verifier's probes again (`runs/wp19/verify/`, hrun light) | 0 | p2_dynamo_seats: 0 of 24 off (was 16); p5_throw: nothing of the bend kept (spineX 0, chestX 0, headX 0.28 = the mode's); p6_sling: sling and beam models visible far, not crowd; (p1 garments, p4 echo faces: the first repairer's reruns, limbs 118-368 from skin, echo faces 0) |
| `owncheck.py --base 8214747 --head fp/wp19 --allow runs/wp19/allow.txt` | 0 | CLEAN (9 files) |
| `git merge-tree --write-tree factory fp/wp19` | 0 | clean against the factory tip 5468239 |

### The v1 holds unchanged by the repair

`out/wp19/repair/same/cmp.mjs` (hrun light) poses every built-in hold kind x the 32 modes and one unknown x struggle 0,
0.5, 1 x sag 0, 1 x 5 moments x no kick, jolt, start with poses.js as the builder left it (e1b3bea) and as it is now:
1,247,400 values compared, 0 differ; the wheel's pace the same for every `sp` (junk, negative, real, past 3). So the
holds sheets the builder and the verifier read stand for this head too (only the registry's broken-pose branch and
the inlined arithmetic changed); the full people suite in Chromium is green at it.

### Pictures read (re-verification of findings 1 and 2)

`out/wp19/repair/sheet/crowd_sheet.mjs` (hrun wp19 browser, rc 0, no page errors) draws crowd figures through the real
look -> colours -> face path (`F.faceNow()` for each hold, `Crowd.setLook(..., face)`):
* `out/wp19/repair/sheet/crowd_a.png` - the verifier's five figures: (1) skin e2b896 in trousers e0b694 of her own tone:
  the trousers drawn in one muted mauve-grey from the hips to the ankles - trousers, not bare legs; (2) a long dress and
  long sleeves of her own skin tone: the whole garment, sleeves and legs included, one darker shade apart from her face;
  (3) dark skin, short purple sleeves (the upper arm purple above the split, bare forearms), trousers close to her skin
  drawn lighter - trousers; eyes closed in `endure` (lids 0.15); (4, 5) the Echo's stand-ins seated, in silence: the face
  at rest, the mouth a closed line. Faces worked out: frame/endure 2, echo/silence 0.
* `out/wp19/repair/sheet/crowd_b.png` - faces by mode: the Echo in panic, terror and struggle wears the uneasy face (a
  closed, wavering mouth), speaking the face at rest - never the open mouth; a frame woman in panic the afraid face, dozing
  eyes closed, watching at rest. Every figure clothed (torso, waist, hips in garment colours; bare only what the table
  leaves bare: forearms under short sleeves, shins under a knee-length skirt), poses neutral (standing, seated).

And the people gallery at the final code (`tools/hollow_people_gallery.mjs --only holds,cradle --zoom 0.8`, hrun wp19
browser, rc 0, console clean; `out/wp19/repair/gallery/hollow_holds.png`, read in four parts `holds_part1-4.png`, and
`hollow_cradle.png`): the berth lying supine in the pod, the frame upright with the wrists a little out (endure,
struggle, sag), the cocoon's crossed arms, the loom seated with the forearms forward and crowned (work, resist), the
memory chair reclined, the cradle curled on her side, the organ standing with the head back, the wheel walking in place
and crowned, the Maw standing, the echo seated in her robe with her hands in her lap, the beam and the sling floating -
every woman clothed, every pose neutral, nothing that reads as sexual, no gore; a junk mode harmless. As the builder's
and the verifier's sheets (the poses' numbers are unchanged, above).

### Residue for other packages (added by the repair)

* **WP-18 (devices.js)**: `KIND.dynamo.seats` = `[[-0.9, -3, 0, 0], [0, -3, 0, 0], [0.9, -3, 0, 0]]` mirrors slots 0 and 2 and
  spaces them 0.9 m; the server (v1 hive_gen and the v2 deck3 alike) seats the walkers on the blueprint's walker cells,
  slot s at local x = 1 - s: `[[1, -3, 0, 0], [0, -3, 0, 0], [-1, -3, 0, 0]]` (checked: with devices.js's facing turn,
  that is exactly standins.js's tile-less seat, which section K proves against Devices.make). Once WP-18 merges, its seats
  win over the v1 table until WP-20's `g.sc` arrives, so this needs fixing there.
* **WP-18 (devices.js), managed mode**: the crowd now draws a live woman only at a device the manager has not hidden
  (`Standins.drawsAt`); `_updateDev` hides a device past its far tier, on a hidden deck or under the cutaway, and her
  model then draws her. The builder's note stands: call `standins.device` (f.dt 0) for broken or growing devices too, so
  a woman who arrives at one far off is drawn by the crowd rather than by her model at that distance.
* **Pose modules (WP-31 and the D-wave)**: a pose is posed for a few of a frame's figures - too few for V8 to inline the
  helpers it calls; a computed number passed to a helper (or returned by one) is boxed. Pass helpers constants or write
  the arithmetic out (poses.js's registry comment says so). test_hollow_standins' heap bound will show it.

### Deviations of the repair

1. The heap bound (finding 7) is the whole floor's 96 B/frame (median; 160 mean), not CLIENT 0.4's 256 for the whole
   device frame: the crowd measures 2 B/frame in a clean process, 16 / 66 in the suite after its other sections (some
   property loads stay generic there; stable over 7 runs); the bound leaves the rest of the 256 to the manager. It is a
   steady state, as CLIENT 0.4 means it ("once warm"): in a clean process the floor allocates 325 B/frame after 300
   frames, 96 after 1,200 and 2 from 2,400 on, while V8 tiers the pose code up; run before the suite's other sections,
   section I's own 2,400-frame warm-up does not get there (1,074 B/frame) - so the section keeps its place.
2. Finding 3 went one step past the verifier's fix (a device record): under the manager v2's hook the crowd draws nobody
   at a device the manager hides, so crowdDraws also asks `Standins.drawsAt(key)`; the same-frame hand-back in hide()
   writes her entity's `_crowd`/`_shown` and shows her model (standins.js reads those flags already).
4. No other file was touched; owncheck CLEAN (9 files); the branch merges cleanly into the factory tip (5468239).

### Resumed round (Dec 19) - progress log

* 02:35 - reviewed 3977148 and ffa9019; at ffa9019 test_hollow_standins has 1 failure (section K still compares the
  dynamo against body_at's no-walk branch: the WIP's seat change is right, the test is next).
* 02:44 - `5468432`: the tests that prove the WIP's fixes of findings 3, 4, 5 and the hysteresis coming from near (8);
  each red with the old code put back on a scratch copy (`out/wp19/repair/mutate_r.py` + `muts_step1.py`: 6 caught, 0
  missed), green now.
* 02:46 - `f55d0d9`: finding 3 completed - the crowd takes a far captive only where it draws (not at a device the manager
  v2 hides: far tier, hidden deck, cutaway); a hide() hands her back to her model the same frame. Section M proves it
  (`muts_step2.py`: 2 caught).
* 02:50 - `b6e4d04`: finding 6 - a carried kind's stand-ins ride its slot frames (section G; `muts_step3.py`: caught).
* 02:51 - `c4db084`: finding 9 - ropes hidden while the crowd draws her; finding 8 - the v1 loom/dynamo crown sockets
  pinned (test_hollow_ufo_client; `muts_step4.py`: 4 caught).
* 02:53 - `6042c6b`: finding 11 - the capsule's 'dock' kick at the trip's end (reroute moves it, 4..25 s clamp); finding
  12 - a crowd captive's labels placed every frame (sections H and N; `muts_step5.py`: 4 caught). Light suites green:
  standins, people --no-browser, ufo_client, devices, motion_client, placement, client_state.
* 02:55 - `4b3a03f`: finding 8 - G9 lying per hold and the registry's curl (people); moods offset by seed (standins); `muts_step6.py` 2 caught, `muts_step7.py` 1 caught.
* 02:55 - `4e133b3`: finding 10 proved (a live crowd figure's crown is her own; `muts_step8.py` caught).
* 03:09 - `db34ae7`: finding 7 FIXED at the root (helper calls boxing doubles in rarely taken cases: the loom's jerkOf, the wheel's fin(sp)); floor 434 -> 2 B/frame in a clean process; section I bounds 96 B/frame both drivers (16 / 66 measured in the suite); `muts_step9.py`: the old code caught (304/322).
* 03:13 - acceptance at the head: standins (light), people (browser, full: Chromium compiles), ufo_client, devices,
  motion_client, placement, client_state, biomech, words - all rc 0; the verifier's probes p2, p5, p6 pass; the crowd
  sheet (`out/wp19/repair/sheet/crowd_a.png`, `crowd_b.png`) rendered under the browser lock and read.
* 03:16 - `5f7052f`: the hub's dispose clears pending capsule arrivals; owncheck CLEAN; merge-tree against factory
  5468239 clean; the v1 poses bit-identical to the builder's (1,247,400 values).
* 03:23 - the people gallery's holds and cradle sheets rendered at the final code (hrun browser, rc 0, console clean)
  and read: all clothed and neutral. Report and repair_report.json final.
