# WP-19 doc delta (plan 4.6) - for the I-C closer (updated by the repair round: faces, garment limbs, the crowd's reach, carried stand-ins, the dock kick, ropes, tests)

WP-19 edits no shared doc. Below, file by file: the anchor, the exact old text (whole lines as `docs/` has them at
`factory` 8214747; every old block checked with `grep -F` there, unless the note says it is another package's new text)
and the new text.

Other deltas touch some of the same paragraphs: WP-04, WP-07 and WP-08 reword the browser file list of `docs/hollow.md`
(section 1 here is therefore written as two phrase edits that apply on top of whichever wording is there); WP-09
rewrites part of the `test_hollow_people.py` row of `docs/testing.md` (section 5 here inserts at the row's END, which
WP-09 does not touch); WP-10 replaces the `* **Checks**` bullet of `docs/client.md` (section 4 here edits WP-10's new
text) and inserts its part-library bullet after `* **Devices**` (section 2 here inserts before `* **Devices**`).

## docs/hollow.md

### 1. Anchor: the client file list under "## Files" ("Browser, `web/js/hollow/`: ...")

Phrase edit 1 (insert): after the words
```
`poses.js` (device poses; used by person.js),
```
insert (on the same line; rewrap as you like)
```
 `poses_all.js` (`poses.js` with every registered pose module; the browser and the Node tests import it), `standins.js`
(tile looks, the stand-ins and the crowd: every far or unseen woman in a device, all in one draw),
```

Phrase edit 2 (replace): whichever of these two wordings the paragraph has by then
```
crown cables, memory needles on the generalised chain)
```
```
crown cables, the memory halo's filaments on the generalised chain)
```
becomes
```
crown cables to the crown sockets each kind declares, the Memory Loom's contact filaments on the generalised chain)
```

## docs/client.md

### 2. Anchor: section "## The Hollow's people and machines (`web/js/hollow/`)", the bullet `* **Device poses** ...`

Old:
```
* **Device poses** (`hollow/poses.js`: `holdPose`, `holdGroup`, `holdLying`, `holdOf`, `holdSpeed`, `MODES`): the
  snapshot's `hold` (docs/hollow.md, "hold.k kinds and poses") poses the body - lying in a berth, upright in a frame, a
  cocoon, an organ alcove or the Maw, seated at a loom or reclined in the memory chair, curled in a cradle, kneeling
  under the echo bell, walking the wheel (`sp`), floating in a beam or slung behind a Reaper - and the mode (`hold.m`)
  drives the head, the eyes and the struggle; every `!s.disp` guard in person.js respects a hold, and a held body is
  picked (and looked at, game.js `_nearestLooked`) lying only in a berth or a cradle. Gear: `setCrown`, `setMark`,
  `setClamp`, `setCloak`, and the points tether.js hangs its ropes from (`crownPoint`, `collarPoint`, `gripPoint`).
```
New:
```
* **Device poses** (`hollow/poses.js`, import-free; `hollow/poses_all.js` is poses.js with every registered pose module
  and is what the browser and the Node tests import): the snapshot's `hold` (docs/hollow.md, "hold.k kinds and poses")
  poses the body - lying in a berth, upright in a frame, a cocoon, an organ alcove or the Maw, seated at a loom or
  reclined in the memory chair, curled in a cradle, seated upright on the echo's low bench, walking the wheel (`sp`),
  floating in a beam or slung behind a Reaper - and the mode (`hold.m`: 32 in `MODES`, each giving every field) drives
  the head, the eyes and the struggle. `holdPose(m, p, s, hold, dt, out)` writes into `out` (or an object kept on the
  model) and makes nothing per call; a pose that throws or gives a non-finite angle is drawn standing - nothing it wrote
  kept, its turn off while it stays broken. A hold kind it does not know goes to the pose registry: `registerPose(name,
  {pose, head, recline, lying, curl, speed, group, breath, shut, checks})` (a lower-case name no built-in kind has;
  `HOLD_KINDS` is the built-in kinds, then each registered one; `curl` lets the pose turn her on her side, `shut` keeps
  her face from ever being held open, as the echo's). The helpers a pose module builds with: `gaze`, `face`, `stand`,
  `seat` and `seatLow` (from `SEATS`, the same table as biomech.js's `SEAT_DEFS`: the transit car's seat 0.11 m, knees
  up), `arms`, `restArms`, `breathe`, `floorSit`, `lieBack`, `recline`, `walkLegs`, `flinch`, `kickEnv`. `holdGroup`
  turns the whole figure (the cradle on its side, the sling, a reclining seat about the seated hips - a device's `rc`
  wins, at most 0.65 rad) and puts it back to exact zeros when the hold ends; `holdLying` says which holds lie (the
  berth, the cradle, a registered pose that declares it); `holdSpeed` / `holdSpeedTo` give a walking hold's pace (the
  wheel, a registered walker). Kicks (`KICKS`: start, jolt, launch, dock, stutter, sig, scream, tug, bell, beat - no
  fasciculation, audit E3) are short reactions the hub adds to a held woman's hold for 3 s (`kick`, its age `ka`); the
  arc's `jolt` is a flinch at the sound and the light, never a sag. Every `!s.disp` guard in person.js respects a hold;
  a held body is picked lying (entities.js) only when `holdLying` says so (game.js `_nearestLooked` keeps its own
  berth-or-cradle test). Gear: `setCrown`, `setMark`, `setClamp`, `setCloak`, and the points tether.js hangs its ropes
  from (`crownPoint`, `collarPoint`, `gripPoint`).
* **Stand-ins and the crowd** (`hollow/standins.js`): every occupied slot of a device is drawn by exactly one figure. A
  live woman within her kind's crowd radius (`lod.crowd`, 28 m unless the kind says otherwise, 4 m of hysteresis) is her
  own model; beyond it - and until her model has been built and drawn once - a crowd figure posed by the same hold from
  her model's clock and stride (within 2 cm of the model), crowned only while her snapshot has a crown, her speech
  bubble and name tag still placed every frame; the crowd takes her only where it draws her (a device it draws: never
  slung behind an alien or lifted in a beam, never at a device the manager hides - her model draws her there, at any
  distance), and draws her in the slot her snapshot names even before the tile lists her; a woman the device's tile
  holds but no snapshot carries (a far captive) is a stand-in in the tile's look, on the kind's seat, in a mood from the
  kind's `standin` table (on, off, night, a mix) chosen again every 40-90 s, staggered by her seed; a carried kind's
  stand-ins ride its slot frames. A hidden or unbuilt device draws no stand-ins. A figure's face follows her state,
  never her seed: eyes closed when her lids are low, afraid only in the modes of fear, uneasy in the hard ones - never
  the open-mouthed face for the echo (nor a registered pose that says `shut`). All the figures are one `InstancedMesh`
  of 16 boxes and a crown box each (256 figures, one draw, bmat.js's crowd program), posed every frame within 16 m,
  every second frame to 36 m, every fourth beyond; nothing is made per frame once warm. Looks: the tile's `lk[s]`,
  `a:SKIN:HAIR:HL:TOP:SL:BOT:BK:SHOE:H:B:SEED` (hex colours; hair length 0-3, sleeves 0-2, the bottom 0 trousers, 1 to
  the knee, 2 long; height 140-200 cm, build -3..3, a seed), read by `parseLook` (anything malformed: a default woman
  seeded by her slot) and made from an appearance by `lookOfApp` (the server's G-1 derivation, the same string). The
  garment rule: torso, waist and hips are always drawn in garment colours, and a garment is drawn in one colour wherever
  it is - at least 96 apart from her skin (a skin-toned garment is drawn darker or lighter, away from it) on the
  sleeves, the thighs and the shins too, so it never reads as bare limbs under a band of cloth. Seats: the tile's
  `g.sc`, else the kind's `seats` turned by its facing, else the 14 v1 kinds' own (where the server seats them: its
  `body_at`; the dynamo's walkers on the blueprint's walker cells). The crowd is driven by the device manager's hook
  when the manager has one (`devices.standins`: `device(D, dev, f)` after a device's frame, `hide(D, dev)`, `flush(D)`),
  else by its own update over the manager's records; its frame makes nothing once warm (a floor of 120 figures of ten
  kinds: about 2 bytes a frame). A figure's body accessor (`figureAt(devKey, s)`: `point(joint, [x, y, z], out)`,
  `quat(joint, out)`) is the same as a live model's points.
* **The hub's people calls** (`hollow/index.js`): `kindDef(kind)` (the kind's KIND v2 entry, from devices.js),
  `crowdDraws(hold)` (whether the crowd would draw her: a device it draws), `crowdRadius(hold)`, `holdExtras(hold)` (a
  device's per-slot extras `dev.hx[s]`, merged into her hold by entities.js; the snapshot's own fields win),
  `carriedFrame(hold, pos, rot)` (a `carried` kind's moving slot frame from its `slotFrame`: she rides it, her name tag
  with her; the snapshot's place when the device is not built), `crownOf(hold)` (the kind's `crown` socket for
  tether.js; the loom and the wheel have v1 defaults), `serviceTarget(tend, e, out)` (CLIENT 7.1), `kick(id, name)` and
  `kickAt(pos, slot, name)` (the effects kick: the arc's jolt, a startle, a strike's stutter, a scream, a shock's beat,
  a capsule's launch as it leaves and its dock as it arrives - the trip's `dur` later, 4..25 s, a reroute moving it -
  the peal's bell), and each tile's `lk`/`g` kept from chunk payloads and device states (`tileLooks`, `tileGeom`) for a
  manager that does not keep them on its records.
```

### 3. Anchor: same section, the bullet `* **Ships, ropes, effects** ...`

Old:
```
  tow tethers (ribbed sinew, a sling's pale field), feed tubes with blood pulsing at the frame's flow, crown cables, the
  memory loom's needles; every `hollow_*` effect, with sounds in audio.js.
```
New:
```
  tow tethers (ribbed sinew, a sling's pale field), feed tubes with blood pulsing at the frame's flow, crown cables (to
  the socket a kind declares in `KIND.crown`, following her crown along a rail or a keel; the loom and the wheel by
  default), the Memory Loom's contact filaments resting on her hair - a woman's ropes hidden while the crowd draws her
  far off; every `hollow_*` effect, with sounds in audio.js.
```

### 4. Anchor: same section, the bullet `* **Checks**: ...` AS WP-10's DELTA (its 1b) LEAVES IT

Old (WP-10's new text):
```
* **Checks**: `tests/test_hollow_people.py`, `tests/test_hollow_devices.py`, `tests/test_hollow_ufo_client.py`,
  `tests/test_hollow_biomech.py` (Node, with shader compiles in headless Chromium where it is there) and
```
New:
```
* **Checks**: `tests/test_hollow_people.py`, `tests/test_hollow_standins.py`, `tests/test_hollow_devices.py`,
  `tests/test_hollow_ufo_client.py`, `tests/test_hollow_biomech.py` (Node, with shader compiles in headless Chromium
  where it is there) and
```
(If WP-10's delta has not been applied, make the same insertion in the 8214747 text: `tests/test_hollow_people.py`,
`tests/test_hollow_standins.py`, `tests/test_hollow_devices.py`, ...)

## docs/testing.md

### 5. Row `python tests/test_hollow_people.py [--no-browser]` - insert before the row's last sentence

Old (the end of the row):
```
In headless Chromium: the person's and the glow programs (and the cloaked one) compile without errors |
```
New:
```
Poses v2 (CLIENT 5): G9 over the registry - the ten device poses x the 32 modes and unknown ones x struggle and sag 0 or 1 x every kick at seven ages and none x seven moments, their figure's turn included (715,680 targets) inside the neutral envelope; the arc's jolt never sags a pose (no knee bends further, the head never drops, the hips never sink); a `fasc` kick moves nothing (audit E3); registered poses (a couch with a flinch at the jolt, a bed lying by its mode, walkers by hold and by function, a declared curl on her side) stay inside, and the suite catches registered poses with the legs apart, lying though they do not declare it (judged hold by hold: one that declares lying only dozing or enduring is caught in every other mode), turned on her side without declaring `curl`, sagging at the jolt, throwing or giving non-finite angles - and a broken pose keeps nothing it wrote before it broke (bends, a turned head, its carriage) and its turn is off; names refused (built-in, taken, malformed); `HOLD_KINDS` derived; a registered pose's own `checks` run; holdGroupMath's recline about the seated hips, a device's `rc` clamped to 0.65, holdGroup back to exact zeros; holdLying and holdSpeed through the registry; `SEATS` the same table as biomech.js's `SEAT_DEFS`; the crowd agreement: a live woman and her crowd figure posed by the same hold within 2 cm at 12 joints for every v1 stand-in pose and mood at 1.52, 1.67 and 1.86 m. In headless Chromium: the person's and the glow programs (and the cloaked one) compile without errors |
```

### 6. A new row after the row of `python tests/test_hollow_people.py [--no-browser]`

New:
```
| `python tests/test_hollow_standins.py` | ~1-2 s (Node.js) | (Node, on the browser's own modules, with the real entities.js and hub: CLIENT 11.1 #9, #10) the stand-ins and the crowd (web/js/hollow/standins.js): `parseLook` over 2,000 fuzzed strings never throws (the seed printed; `FUZZ_SEED` changes it), a well-formed look parses to its fields with the height clamped to 140-200 cm, anything malformed is its slot's default woman, one look object per string; `lookOfApp` gives the reference derivation's string for 240 generated women; the garment rule over 2,000 looks (top or bottom her very skin tone in 2 of 5): torso, waist and hips never in her skin colour nor within 96 of it, and every garment box (sleeves by SL, thighs, shins by BK) the garment's own drawn colour, in the crowd's own buffers too, and nothing a device does changes a figure's colours; faces from her state over every kind, mode and lids - never the open-mouthed face for the echo or a `shut` pose, in the buffers through all 32 modes and for a live echo captive the crowd draws; every v1 stand-in kind poses in every mode with finite joints, the standing ones as tall as their look, the lying ones low, the seated ones seated; exactly one figure for every occupied slot every frame (none for an empty one) as a woman comes into the snapshot, waits for her look, crosses her kind's crowd radius and its hysteresis both ways, leaves the snapshot and her slot empties, and none for a hidden or unbuilt device; a woman slung or in a beam drawn by her own model near and at 40 m, one whose tile lags her snapshot drawn by exactly one figure, one at a device the manager hides drawn by her model (the hand-overs included); a captive the crowd draws keeps her speech bubble every frame; a carried hold at its moving slot frame (within 1 mm, her name tag with her), the kind's stand-ins riding it too, and the snapshot's place when the device is not built; a device's per-slot extras and the kicks in her composed hold (3 s, no `fasc`; a capsule's launch and its dock when it arrives); 600 frames of 120 figures of ten kinds make no THREE object and no typed array and at most 96 bytes a frame for the floor (median), on their own and driven by a manager's hook; one InstancedMesh; more occupied slots than the crowd holds never an error; stand-ins' moods every 40-90 s, staggered (even women of one period), in the kind's mix, by night and with the device stopped; the v1 stand-ins' seats against where the server seats them for every facing, slot and height (`body_at`; the dynamo's walkers on the walker cells of real v1 blueprints through `Devices.make`); the tile's seat frames and looks; a live crowd figure crowned only while her snapshot has a crown; the manager's hook (`device`, `hide`, `flush`): near devices every frame, far ones every third, hidden, broken (frozen), removed with and without a word |
```

### 7. Row `python tests/test_hollow_ufo_client.py` - a phrase in the row

Old (part of the row):
```
crown cables to a loom and a dynamo's axle, ten needles on a memory loom), hidden out of range and freed after;
```
New:
```
crown cables to a loom and a dynamo's axle (their v1 sockets pinned) and to the crown socket a kind declares (`KIND.crown`: a stair's rail, a galley's keel, following her crown along it; none for a kind that declares none), ten contact filaments on a memory loom and no needle), hidden out of range or while the crowd draws her, and freed after;
```

## Not docs, but for the closer and the coordinator

* `tests/test_hollow_ufo_client.py` passes from WP-19 to WP-26 (Appendix A); its crown-cable checks use two synthetic
  kinds through `hub.crownOf`, so they do not depend on WP-18's KIND entries.
* WP-26 (person.js): the long skirt's hem through the floor on the car's low seat (and the echo's bench) - the exact
  change is in `runs/wp19/report.md` ("Residue for other packages", 1) and `runs/wp19/wp26_person_skirt.diff`.
* game.js (WP-12's file in this phase): `_nearestLooked` keeps its own `hk === 'berth' || hk === 'cradle'` test
  (game.js:581-584); a registered lying pose (WP-31) is not picked lying there until it uses `holdLying` from poses.js
  as entities.js now does.
* WP-27 (galleries): the people gallery has no `standins` sheet yet and draws no bench under the echo; WP-19 read the
  crowd through a scratch sheet (`out/wp19/tools/standins_sheet.mjs`, report "Pictures read").
* WP-31: `poses_all.js` gets one `import './pose_<key>.js';` line per pose module (the comment in the file says where).
* WP-18 (devices.js): `KIND.dynamo.seats` mirrors slots 0 and 2 (and spaces them 0.9 m): the server seats the walkers on
  the blueprint's walker cells, slot s at local x = 1 - s - i.e. `[[1, -3, 0, 0], [0, -3, 0, 0], [-1, -3, 0, 0]]` (repair
  report, "Residue").
