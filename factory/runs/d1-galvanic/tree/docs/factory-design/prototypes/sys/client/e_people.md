
---------------------------------------------------------------------------------------------------------------------

## 4. People: tile-borne looks, the crowd, carried holds, hold extras and kicks (`standins.js`, `entities.js`)

Only 88 people live at once, nearest first; the snapshot carries people within 72 m. A large hive holds ~ 140-240 women,
so most occupied devices have nobody live in them (decision 5). Three mechanisms fill the factory:

* **stand-ins**: a device whose tile says a slot is occupied but whose occupant is not in the snapshot draws a cheap
  animated figure from the tile's look, posed by the same `holdPose` as a live woman;
* **the crowd LOD**: a live held woman farther than her kind's `lod.crowd` is drawn by the same cheap figure (her own look
  and her live hold), and her full model is hidden - people are the largest draw cost (3.10);
* **carried holds**: on moving devices a live woman is placed by the device's own slot frame, so she moves with the wheel,
  the boom, the floor or the capsule exactly.

### 4.1 The tile look `lk` [I-5]

`tile.lk[slot]` is a string or null: `a:SKIN:HAIR:HL:TOP:SL:BOT:BK:SHOE:H:B:SEED`

| field | meaning | server derivation from `NPC.appearance()` (`npc.py:240`) |
|---|---|---|
| `a` | grammar version | constant |
| SKIN, HAIR | `rrggbb` | `app.skin`, `app.hair` |
| HL | hair length 0 cropped, 1 short, 2 shoulder, 3 long | from `app.hairstyle.style` by a table (`long_*`, `hime`, braids -> 3; `bob*`, shoulder styles -> 2; `crew`, `pixie`, `buzz` -> 0; else 1) |
| TOP, SL | the garment over the torso, `rrggbb`; sleeves 0 none, 1 short, 2 long | the first of `outfit.jacket`, `outfit.outer_top`, `outfit.inner_top` with a `col`; its template's `shape.sleeves` (`none` -> 0, `short`/`puff` -> 1, else 2); none -> `6b6458`, 2 |
| BOT, BK | the garment over the hips, `rrggbb`; 0 trousers, 1 skirt or dress to the knee, 2 to the ankle | a dress-like `outer_top` (`shape.kind` in dress, robe, gown, or `length` floor/ankle/shin) -> its colour and 2 (1 if `length` knee); else `outfit.outer_bottom` (trousers/overalls -> 0; skirts by length: floor, ankle, shin -> 2, else 1; shorts -> 1, drawn to the knee), else `inner_bottom`; none -> `4a4038`, 0 |
| SHOE | `rrggbb` | `outfit.feet_outer.col`, else `2a2420` |
| H | height in cm (140..200) | `round(app.h * 100)` |
| B | build -3..3 | `round(clamp((app.fat - 0.2) * 8 + app.build, -3, 3))` |
| SEED | 0..99999 | `app.seed` |

Written at every put, put_record and transfer, cleared on every release (one string per slot, ~ 50 bytes: a Shelf tier of
ten is ~ 500 bytes a push, pushes happen on change only). Out of the world the server must not load a record to make it:
the look is computed when she is taken or created (prefill) and cached in her index mirror (`sm["hl"]`), which
`put_record` reads. Never derived from anything but clothing and hair colours, height and build.

Client: `parseLook(str)` validates every field with

```
^a(:[0-9a-f]{6}){2}:[0-3](:[0-9a-f]{6}):[0-2](:[0-9a-f]{6}):[0-2](:[0-9a-f]{6}):\d{3}:-?[0-3]:\d{1,5}$
```

(ranges clamped after the match); anything malformed -> the default look (skin `c9a27e`, hair
`3a2a1a`, HL 2, top `6b6458` long sleeves, bottom `4a4038` to the ankle, shoe `2a2420`, 165 cm, build 0, seed from the
slot key). Parsed looks are cached in a 512-entry LRU keyed by the string (a parse allocates only on a new string).
`lookOfApp(app, REG)` derives the same fields for a live person in the browser (REG.clothes gives the templates, as
`skin.js` `templ` does), cached on the entity (`e._look`, recomputed when its appearance changes).

### 4.2 The figure (16 boxes, one draw for all)

The people are box figures with painted skins (person.js); a stand-in is the same figure in flat garment colours, lit like
the devices. Measures for an adult woman (skin px; `D = 0.05 * B`, B the look's build -3..3 read as a body-fat offset):
chestW `7.55 + 1.6D`, chestD
`3.8 + 2D`, waistW `6.85 + 3D`, waistD `3.5 + 3.2D`, hipsW `7.9 + 2.8D`, hipsD `4.25 + 2.6D`, hipsZ `0.18 + 0.24D`, armW
`3 + 1.1D`, armD `4 + 1.1D`, thighW `4.05 + 1.4D`, shinW `3.55 + 1.2D`, legX `thighW/2 + 0.19`; chestH 6, waistH 2, hipsH 4,
upperArm 6, lowerArm 6, thighLen 6, shinLen 6, head 8, legLen 12, total 32; metres per skin px `s = H / 100 / 32` (these
are person.js `_measure`'s numbers for a slim adult woman with no bust shaping: the stand-in's torso is a plain box).

| # | box | joint | centre (px) | size (px) | colour (above / below the split) |
|---|---|---|---|---|---|
| 0 | head | head | 0, 4, 0 | 8, 8, 8 | SKIN; the front face samples `bio_face<k>` (dark marks multiplied in) |
| 1 | hair cap | head | 0, 6.6, 0.3 | 8.6, 3.2, 8.6 | HAIR |
| 2 | back hair (HL >= 1) | head | 0, 8 - L/2, 4.4 | 8.2, L, 1.6 (L = 4, 9, 15 for HL 1, 2, 3) | HAIR |
| 3 | chest | chest | 0, 3, 0 | chestW, 6, chestD | TOP (always) |
| 4 | waist | spine | 0, 1, 0 | waistW, 2, waistD | TOP (always) |
| 5 | hips | hips | 0, 2, hipsZ | hipsW, 4, hipsD | BOT (a dress: its colour) |
| 6, 7 | upper arms | shoulders | 0, -1.5, 0 | armW, 6, armD | SL 2: TOP; SL 1: TOP above 0.55 / SKIN; SL 0: SKIN |
| 8, 9 | forearms | elbows | 0, -3, 0 | armW - 0.2, 6, armD - 0.2 | SL 2: TOP; else SKIN |
| 10, 11 | upper legs | hips L/R | 0, -3, 0 | thighW, 6, thighW | BOT |
| 12, 13 | lower legs | knees | 0, -3, 0 | shinW, 6, shinW | BK 0 or 2: BOT; BK 1: SKIN |
| 14, 15 | feet | ankles | 0, -0.6, -0.8 | shinW, 1.2, shinW + 1.8 | SHOE |

`Crowd` (`standins.js`): one `InstancedMesh` of a unit box (24 vertices) with `cap = 256 * 16` instances and attributes
`iC0` (vec3), `iC1` (vec3), `iP` (vec4: split height 0..1 from the box's bottom, face layer index or -1, sky light, block
light), the `crowd` material (`CROWD_FRAG`: colour by `vObj.y + 0.5 < iP.x ? iC1 : iC0`; on the head's front face the face
layer's alpha darkens the skin to 25 %; `worldLight` + the lamps; a 15 % top-to-bottom shading; fog; uCut). Figures own
stable slots (a Map from `"dev key:slot"` or `"ent:" + id` to a block of 16), freed blocks are zero-scaled and reused;
`count` is the high-water mark. Writes go through `addUpdateRange` for the dirty blocks only. One draw call for every
stand-in and every far captive in view.

### 4.3 Posing a figure (no allocation; the same poses as the living)

```
per figure, at its cadence (every frame <= 16 m, every 2nd <= 36 m, every 4th beyond; deck-hidden: never):
  M = this._m   // a reused fake model: {B, s, t, holdPh, phase, dims: {H, s, legLen}}
  M.B = standinB(look.b) (a cached table of 7 builds); M.s = look.h / 3200; M.t = time + figure.t0
  M.holdPh = (look.seed * 0.618034) % 1 * TAU                  // each woman her own phase (rows never move in step)
  if holdSpeed(H) != null: M.phase += holdSpeed(H) * dt / (stride 0.55 m) * TAU
  H = figure.hold (reused): k = pose of the slot; m, sg, sa, ey from standinMode (4.3.5); extras from KIND.hx
  holdPose(M, P, S0, H, dt, O)                                 // poses.js, with the reused out object O
  figure.cur[j] += (P[j] - figure.cur[j]) * (1 - exp(-dt * 6))  // Float32Array(32) per figure: eased like person.js
  fk(M, figure.cur, O, root, J)                                 // 17 joint matrices into a reused Matrix4[17]
  for each box: inst = J[joint] x T(centre) x S(size) (scaled by s)  -> crowd.setMatrixAt, colours set once per look
```

`fk` mirrors person.js's joint application exactly (person.js `update`, wave-0 lines ~1196-1250): root rotation
`(-lie*PI/2, spin + lie*PI, 0)` and lift `lie * (hipsD/2 + hipsZ + 0.1) * s`; hips at `lerp(hipsY, (H*0.09)/s, lie)` with
the feet-on-the-floor rule for `follow` poses (`hipsY = -lowest + (hipsY - legLen)`); spine/chest/neck/head rotations with
`lean`; head pitch `clamp(headX, -0.5, 0.6)` (0 when lying), yaw `clamp(headY, -1.22, 1.22)` (0 when lying unless
`headLying`); shoulders in ZXY order. The whole-figure turn comes from `holdGroupMath(H, M, out)` (exported by poses.js;
`holdGroup` itself now calls it) applied to the root's matrix. A test (11.3) poses a real `HumanModel` and a figure with
the same hold and compares 12 joint world positions within 2 cm.

**4.3.5 Her mode when nobody is there to choose it.** Out of the world a captive has no mind; a stand-in's mode is
chosen in the browser, deterministically, from the device and the hour:

```
standinMode(kind, dev, slot, look, t):
  T = KIND[kind].standin || {on: 'endure', off: 'watch', night: 'doze', mix: [['despair', .15], ['listen', .1]]}
  epoch = floor((t + seedOf(look) % 61) / (40 + (seedOf(look) % 50)))         // a new choice every 40-90 s, staggered
  r = hash01(seedOf(look) * 31 + epoch)
  night = game.env.daylight < 0.25 && T.night
  base = night && r < 0.6 ? T.night : (deviceOn(dev) ? T.on : T.off)
  pick from T.mix by r (cumulative) else base
  sg = 0; sa = T.sa ? T.sa(dev, slot) : 0; ey = MODES[m].lids
```

Each kind's `standin` table is in section 6. The pose blend (`cur` easing) makes a change a 0.6 s shift, never a snap.

### 4.4 Which figure draws a slot (exactly one)

For each occupied slot `s` of a device (`tile.occ[s]` non-null), in `_updateDev`:

1. `e = dev.slots[s]` (a live entity whose newest `hold.at` is the anchor and `hold.s === s`):
   * `e` with a built model and `dist(e) <= lod.crowd`: **the live model** (nothing else draws her);
   * `e` with `dist(e) > lod.crowd + 4` (hysteresis), or no model built yet: **the crowd, from her live hold** (her look
     from her app; `e.obj.visible = false` - entities checks `e._crowd` before animating and skips her model's update
     except every 8th frame so its state stays fresh);
2. no live `e`: **a stand-in** from `dev.lk[s]` (or the default look if the tile has none yet).

A stand-in that becomes live hands over without a gap: the crowd keeps drawing until the live model has been built and
placed once (`e.model && e._hdevF`), then hides its block. Empty slots draw nothing; a slot whose `occ` turned null fades
nothing - it simply goes (the release has its own fx).

### 4.5 Carried holds, hold extras and kicks (`index.js`, `entities.js`)

* `hub.carriedFrame(hold, outPos, outRot)`: for a hold whose kind is `carried` and whose device is built, the kind's
  `slotFrame(D, dev, hold.s, out)` gives the world position and yaw; `entities._step` uses them instead of the snapshot's
  position (her name tag and speech bubble follow); otherwise the snapshot as today. Carried kinds: carousel (the wheel),
  drover (the boom), lavage (the floor), inmost (the hammock's beat), throatway (the docked capsule).
* `hub.holdExtras(hold)`: the device's per-slot extras object (filled by `KIND.hx` in its `frame`, reused); entities keeps
  a reused `e._hold` and copies the snapshot hold's own fields (`k m sg sa ey at f s sp`) and the extras into it each frame,
  and passes `hold: e._hold` in the state it already builds for `model.update` (no new allocation). Extras keys in use:
  `u` (a phase or progress 0..1: the floor, the stroke, the beam, the stall), `rc` (a recline angle that moves: the
  orrery's couch), `st` (the carousel station), `sk` (Mirror Hands' trade), `tmp` (the Thorn's fever 0..1), `bp` (the
  Lung's breath phase), `sup`/`sat` (the Drover's supported arm and eased-down), `perch` (the Vigil's perch), `car` (who
  carries at the Yoke), `lim` (the Arbour's limb), `cup` (the Palate's cup), `ship` (an oar shipped), `drn` (a drain or
  draw 0..1 that slumps her), `gz` (a gaze target `[x, y]`), `ach` (the Root Bloom's ache).
* `hub.kick(id, name)`: a short imposed motion; entities puts `kick` (name) and `ka` (seconds since) into `e._hold` for 3 s.
  Kicks: `start` (the startle bell), `jolt` (the arc), `launch` and `dock` (a capsule), `stutter` (the Lung), `fasc` (a
  Galvanic fasciculation, seeded in the browser), `sig` (a spark reaching a Ganglion knot), `scream` (a relay's scream),
  `tug` (the Drover's clutch slipping), `bell` (a Carillon peal heard: heads turn toward the well), `beat` (the Heart's
  shock). Stand-ins receive the same kicks from their device (`figure.kick`).

### 4.6 People outside devices (small, optional)

* The called walk [I-11]: a hushed woman walking a Carillon call (`s.called`) gets person.js's walk with the stride x 0.7,
  arms closer to the sides (shZ -/+0.03), the head bowed 0.25, the gaze unfocused (`lids 0.6`): the dazed, obedient walk
  the selection describes, without any word on screen.
* Leaving a capsule: person.js's existing `dizzy` anim is the stagger the Throatway's rework asks for.
