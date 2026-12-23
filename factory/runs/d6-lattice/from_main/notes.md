# WP-D6.1 lattice: findings of the first builder (main machine), for the successor. Written Dec 23 09:4x UTC

State: **nothing committed** on fp/d6-lattice (tip f43b66c = factory-next). **No suite, no gallery and no gate was run.** Run were only: `try_draft.py` and `try_draft.py --strict` (the row, the lines and the module load
through the real loaders, also with live=True: both load), node --check on the two JS drafts, and the ring's arithmetic. All else below was READ in the code of f43b66c, not measured.
`needs.md` observations for others, `design.md` the design, `draft/` drafts: row and lines complete for a first pass; dev_lattice.py without its panel, scores, body_text, exposure and flew; the pose complete, untested;
kind_lattice.js a skeleton (finger bones only); tests/kinds a first three checks; the docs page an outline. Line numbers are of f43b66c.

## Checklist
- [x] coordinator notes, EARLY_START, decisions, plan 0-0.4/2.0/D6/9/App, selection, integration, ECONOMY, CONTROLS, CLIENT, LAYOUT rows of the lattice
- [x] code: kindspec, devices (Kind), alloc, cantor, background, economy, growth, alarm, social, captive_mind, captive_lines, panel, panel_math, panel_text; biomech, bmat, devices.js, kinds_common, poses, chores, standins outline
- [x] devkit demos (economy, panel, mind, client, look) and wp31r/interface.md: the best templates there are; `demo/mind/mount.py` mounts a draft folder over a tree BEFORE the stubs land
- [ ] fx.js/audio helpers, widgets.js, hollow_people suite, the galleries beyond their usage headers
- [ ] everything after that (drafts tested, model rendered, gates)

## Identity (all sources agree)
key lattice, "Reckoning Lattice", alien ("Kaeyrek-Tesh", "the ring that counts"), gen (2,), tier C, module dev_lattice, deck (2,), hall ("cognition_vault",), block {id 505, shape "chair", rgb (190,184,164), light 6}, slots 6, pose "lattice", holds, capacity.
Client aggregator kinds_works.js, client tier hero (registry test expects ("lattice","chair","works","hero",6)).

## Placement (hive2/deck2.py crown(); specs.json of fp/wp31r)
Spec lattice:1: a [7,-25,-9], f 1 (EAST, facing the ring's centre), fp [8,-23,-12,13,-21,-7], stand [6,-25,-9],
sc cells [[14,-25,-9,3],[12,-25,-7,0],[9,-25,-7,0],[7,-25,-9,1],[9,-25,-12,2],[12,-25,-12,2]]. Slot 3 IS the anchor chair (bearing 180); the others and the centre cell (10,-25,-10) are hollow_socket parts.
Ring centre (11,-9) = ((fp0+fp3+1)/2, (fp2+fp5+1)/2); relative to the anchor cell's floor centre (+3.5, -0.5) in world axes for f 1.
The cells are NOT a circle: relative to the centre (3.5,.5)(1.5,2.5)(-1.5,2.5)(-3.5,.5)(-1.5,-2.5)(1.5,-2.5).
**Answer: override body_at** with the exact circle r 3.1 every 60 deg (0.64 m off the cell for slots 0 and 3, 0.19 m for the rest):
  dx,dz = DIRS[f]; a3 = atan2(-dz,-dx); th = a3 + radians(60*(slot-3)); x = cx+3.1 cos th, z = cz+3.1 sin th; yaw = atan2(-(cx-x), -(cz-z)); no fp (a bare test device): super().body_at().
The tests allow it: framework2 wants only tile.g.sc == body_at frames (1 mm); own-cell placement is checked only for stub kinds without a body_at.
**CONFLICT** CLIENT 6.21 says seats [2.6 sin f, .62, -2.6 cos f, PI-f]: radius 2.6 disagrees with the server's cells. The browser must read tile.g.sc (D.seatOf); the kind's `seats` table must equal g.sc of the demo.
g.ax = the centroid of sc = the ring's centre, so with `origin` [0,0,0] the model's frame IS the ring's centre (devices.js _place, 2760).

## Traps, server
- Reckon is credited by NOBODY but this kind's work(): the settle makes only stored lines, cistern water and V1_ADAPT. And nobody decays it: apply the 0.2 a game day in work(), closed form.
- cantor.cross_check(H,hive,dev,colluders): found with p 0.15 x n/6 -> notes.collude for each; **else it ALWAYS sets missions_v2.false_sum**. Call it only when a sum finishes AND the ring's collude sum >= 1.5, else a lone doubter falsifies every sum.
- background.work_one: per sub-step (<= 3, >= 20 s) work() first, then bg() for the women out of the world; those in the world get tick(). So work() must add in-world will flags (ah) and the out-of-world constants itself.
- economy pattern (demo_kind.py): effort = 0 unless ECO.running(dev), else min(1, ECO.rate/max(.6, mx)); nothing PRODUCED in tick; st0 "on": True is the switch, not "somebody sits here".
- st0 must return exactly the row's st keys (runner U1). Generic on/fault/broken/gr/clue may be read in chores' `when` without being in the row.
- Row `med` must list every body/med field the procedure moves, at its true rate, within 10 % or 0.005 (U2): if thinking costs energy, `body.energy` goes into med beside `body.head_pain`.
- Head pain 0.1/gh reaches 0.4 exactly at the 4 gh cap. The runner's `worst` woman (energy .12, 62 y) must be eased at once: energy < .15 is a stop.
- Care verbs: _act_kept undoes any st value a care verb raises unless the row's `harsh` names it "down" (`pause` raises st.pause: harsh {"pause": "down"}) [found by d4-spinneret].
- Exposure: panel_math IN["lattice"] = head, energy; load = max(head/.4, (1-energy)/.85). A verb after which exposure rises, end_t is later or a flag of `procedure` starts is undone and counted in panel.MONOTONE. An eased or paused session must not get longer: DV.lower_end before easing.
- alloc: a body.*/mind.* clause is False for a woman out of the world for ANY op, so "rested" (body.energy > .7) staffs only women in the world. The live loom/dynamo rows do the same: followed, see needs.md.
- restart() refuses the player's hand (hive_hand) and an already running device. known_places are capped 64, pruned > 20 game days.
- No loot for the lattice: there is no economy.LOOT row for reckon and the designs name none; "Copy the sum" is browser-only (O-9).

## Traps, client
- manager merge() keeps only position/normal/uv: anything a shader animates (aT, aW, aK: vein threads, BREATHE, SWAY) must be made in build() once into D.S.g under own names, not in parts().
- Glow values only through glowStep (<= .2 a frame); pulseStep for the phase; glyph uTw <= .2; the swell on cnt eased up .5 s, down 1.5 s.
- Nothing allocated in frame(); fields first written as fractions; D._flex for the filaments and threads (set/hide/commit).
- Her head: D._model(f.occ[..]) or dev.slots[s], then m.j.head.localToWorld (skin pixels; the hair cap's top is about 8.2, HALO_UP 8.7 in devices.js 1209). Filaments end on the crown of the HAIR, never at the face.
- service row = [style, [x,y,z] in the ANCHOR's frame (serviceTarget, index.js 288, ignores g.ax!), prop]. The model's frame is the ring's centre, 3.5 m in front of the anchor: do not reuse model coordinates.
- `sound` radius 16; no kind fx is needed (cnt drives the swell). Hero budget here: draws 9 near / 4 far, 16 k triangles.
- Halls get their own architecture; Cognition Vault's light will be violet and indigo: keep the contrast in the silhouette (bone against dark lacquer), the sphere pale.

## Pose
CLIENT 5.3's case is right as written (seat + restArms(.3,.1,1.25), eyes open, a saccade every .8 s), but pass helpers constants and write arithmetic out (boxing). SEATS.throne h .62, back .06, arm [.82,.32].
Seat height: the seated v1 kinds give the SEAT's surface as body_at's y: echo ay + 0.625 (dev_basic.py:87), memory ay + 0.5 (dev_basic.py:98). For the lattice: ay + 0.0625 + 0.62. The model's `origin` y must then cancel it
(devices.js _place adds g.ax's y, which is the body frames' height), so that model y 0 is the floor.

## Open points in the drafts (marked (?) in the code)
- bg(): the snapshot of a woman out of the world has no body, so head pain and energy cannot fall due there; the draft applies them in catch_up only, and that is not yet capped at her session's end nor equal to 1 s ticks (U8, U9).
- The meaning of a `cap` for a FALLING med field (body.energy) in the row; cocoon's bone is the precedent ("cap": 0.6 beside "in": -0.03).
- made("reckon"): weigh by consensus through Kind.eco_units(hive, dev, res, occ_list), and pass the runner's 2 % rate check (U-E).
- The live woman's lookup inside work() (the draft guesses H.s.npcs); st "on" is not in the plan's st keys while the restart chore reads dev.st.on (ECO.running accepts a device without it).
- mind events "flew" and "slack" are in the row but nothing sends them yet; scores()/body_text() are named in the row and not written.
- economy.learn already clamps reckon to 0..1 and rounds to 6 places.
