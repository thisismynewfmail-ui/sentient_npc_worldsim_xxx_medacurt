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

## Repair round 1 (after the verifier's FAIL, verdict.md) - IN PROGRESS

Repairer on `fp/wp19` (from e1b3bea). Every finding is confirmed first against the branch with the verifier's own probes
(`runs/wp19/verify/`, run through `hrun wp19 light`), then fixed at the root with a check that fails before and passes after.

Confirmation (05:47-05:55, at e1b3bea):

| # | finding | confirmed? | evidence (this branch) |
|---|---|---|---|
| 1 | garment rule only on boxes 3-5 | CONFIRMED | p1_garment.mjs: skin e2b896 in trousers e0b694 -> hips a1837c (144 from skin) but thighs/shins e0b694 (6); skin-toned long dress -> arms and legs 5 from skin; skin-toned long sleeves -> chest 4a3033 but arms 8f5c3e (6) |
| 2 | echo stand-ins with the open-mouthed face | CONFIRMED | p4_echo_face.mjs: seed 1003 in `silence` and 1007 in `speak` wear face layer 3 (textures.js bioFace k 3: wide eyes, a filled ellipse at the mouth) |
| 3 | sling/beam holds vanish past 32 m | CONFIRMED (code) | hooks.py 307/311: neither hold has `at`; entities.js sets `_crowd` for any hold (crowdRadius falls back to 28); standins `_addOne` indexes only holds with `at` |
| 4 | broken registered pose keeps finite writes | CONFIRMED | p5_throw.mjs: spineX -1.2, chestX -0.4 (sum -1.6; G9 limit -0.75), headX 1.18, headY 1.0 after a throw; the same after a NaN |
| 5 | dynamo tile-less seats mirrored | CONFIRMED | p2_rows.json (hive_gen blueprints through Devices.make): slot s at (s - 1) m along DIRS[(f + 3) & 3], y a - 3; V1_STANDINS follows body_at's no-walk branch (+-0.9 along DIRS[(f + 1) & 3]) |

Fixed so far:

* **1 + 2 (and 10)** - commit `3977148`. standins.js `boxColours` works out the drawn garment colours once and uses
  them on every box CLIENT 4.2 draws in TOP or BOT (sleeves by SL incl. the part above the split, thighs, shins by BK);
  `faceOf(kind, mode, lids)` picks the head's face layer from her state (closed eyes under lids 0.42, afraid only in
  panic/terror/claustro/break, uneasy in the hard modes), never the afraid face for the echo or a registered pose with
  `shut` (poses.js registry doc); `Crowd.setFace` rewrites the face alone on a mode change. A live crowd figure is
  crowned only by her own snapshot's crown (finding 10). Proof: the new checks FAIL on e1b3bea's standins.js (log
  `out/wp19/repair/failbefore_f1f2.log`: 3 garment-limb checks fail - closest garment part 0 from skin - and the
  faces section cannot run) and PASS after (`hrun wp19 light tests/test_hollow_standins.py` rc 0: 31,816 garment parts
  over 2,000 looks, closest 96; echo faces in 32 modes x 8 seeds never 3). The verifier's probes after: p4 echo faces
  all 0 in silence/speak; p1 limbs 118-368 from skin.
