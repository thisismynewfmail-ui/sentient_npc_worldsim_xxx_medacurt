# WP-D1.4 `stepmill` - Endless Stair: hand-over notes of the first builder (main machine, Dec 23, 09:10-09:53 UTC)

STATE: everything below is READING and ARITHMETIC. Nothing was committed, no repository file was touched, no suite, gallery or
owncheck was run, no picture was rendered. `design.md` = the design with my answers; `draft/` = first drafts, NEVER EXECUTED
(see the header of each file); `needs.md` = faults and gaps in shared code. Line numbers: factory-next f43b66c.
Marked [read] = I read it in the code; [sum] = my own arithmetic, unproven; [guess] = check it.

## 1. Traps (file:line)
- [read] THE MODEL'S AXES. CLIENT 6.24 draws the drum along local x. The real placement (hive2/deck3.py:186-198) is WEST with the
  anchor (the axle's end block, stays visible) at the EAST end. `devices.js _place` yaws the model -f*PI/2, so for this device
  local +x = world -z (the climbers' side) and local +z = world +x (toward the anchor). So: THE DRUM LIES ALONG LOCAL Z, stall i at
  z = -6 + i (stall 5 beside the anchor), climbers face local -x: seat yaw +PI/2. Turn every CLIENT coordinate accordingly.
- [read] The model's origin on a live tile = anchor floor centre + g.ax (= centroid of the server's body_at, devices.py:1804) minus
  KIND.origin; without g it sits on the anchor. So KIND.origin must be the seats' centroid in the anchor frame, and KIND.seats must equal
  body_at (test N-5b, test_hollow_factory_client.py:30, 1128).
- [read] `Kind.body_at` default (devices.py:1318) puts her on the cell's floor centre + 0.0625. A stair needs its own body_at
  (forward onto the step and up). dev["body"] is made once in `make` (devices.py:1723-1731), so body_at must not depend on state.
- [read] `hollow_socket` stools (0.625 m, drawn by the terrain, never standable) stand at world z 17..18 under the drum: local
  x -1.5..0.5, z -6.5..0.5. The drum and its back cowl must cover them. Cells z=19 and x=38 stay walkable: geometry there slim or overhead.
- [read] Handbook 06 (devkit/06_look.md 1.2): `o.lean` > 0 leans BACK. The design's lean .12 for this pose must be NEGATED (-0.12).
- [read] Stand-ins ignore `hx.sp` (standins.js:962-966, 1052: `sp` is in BASE_HOLD, H.sp = NaN). Drive the legs of live and stand-in
  climbers from an extra key (I use `u`, the paddle phase 0..1, and `st` 1 = her stall stands still) through KIND.hx.
- [read] A key in the server's snapshot hold wins over the same key from hx (entities.js:782-791): do not send `u` from `snap`.
- [read] The people gallery does not compose hx: name `u`/`st` in the pose's own `gallery` holds.
- [read] poses_all.js must use `export {} from './pose_stepmill.js';` (a bare import breaks test_hollow_people.py's copier).
- [read] The devices gallery places the device with f = 0 on a flat podium, anchor as a plain 1 m cube, no stools, no tile g; every camera
  targets the ANCHOR cell's centre + view[0]. The drum is 6.5 m long with the anchor at one end: choose dist/az/az2/detail generously.
- [read] The line shaft in the column turns at w = 1.6 * levels.tq (conduits.js:1435-1438), eased; its run starts at
  [38.5, F3+5.5, 18.5] (tubes.py:60) = local (-1.0, 5.5, -7.0). My shaft must arrive there and turn at the same speed.
- [read] Crown: the framework takes it off for freed, rescued, bound only (devices.py:235, 2415, 2465); a transfer to an uncrowned kind
  too (2192). For floor, power, gone, admin MY `on_free` must do it: holds.crown_off(H, n, why="released", by=by) (holds.py:1855) in the
  world, holds.crown_off_record(H, rec, why="released", by=by, conn=conn) (1871) on a record. Both quiet (no pain, no scar).
- [read] KS.CROWNED holds every row with crowned=True, live or not (kindspec.py:1307); the live ones are filtered at 1345.
- [read] `jam` must be `Verb(trap=True)` (audit F6): offered only with nobody on the stair, so it is never a step of her release.
- [read] tick runs about once a REAL second whatever the clock's speed: chatty events need a real-time floor (dev_dynamo.py `_ready`),
  proven at 60x. Pulse rule of the loom: 8 clock s AND 4 real s apart (dev_loom.py).
- [read] torque = clamp(sum over unbroken stairs of 0.15 x workers() x rate), tau 30 s. workers() asks Kind.eco_units first
  (economy.py:695-715): that is where stopped stalls, resisting (x0.4), a slump and the drum dial weigh in. If eco_units answers, it must
  apply tone_f (0.7 + 0.3 tone, missing = 0.8) and grip_f (0.85 + 0.15 nerve[deck]) ITSELF: workers() returns its number as it is.
- [read] exposure key in panel_math: IN["stepmill"] = drum 0.4..1, rate 0..2, still FLAG; load = 0 if still else drum*rate (453, 604).
  The number the panel passes as `rate` is strain rate relative to 0.07/gh.
- [read] Word scans: many everyday words fail (see tests/test_hollow_words.py and test_hollow_lines.py:87-91); any player-visible form of
  the verb "to s-t-r-i-p" fails; so does the adjective for a soft shine that starts like "lust...". In captives' lines also slang and "marked".
- [read] tests that name the kind: test_hollow_economy.py:980 (makes torque heat, eats crowns power), test_hollow_factory_client.py:138,
  test_hollow_panel_math.py:79-174, test_hollow_cantor2.py:247-258, 835-850, 1211, test_hollow_ufo_client.py:526-543 (its own mock socket:
  follow 'x' in a mock frame; it does not constrain ours).
- [read] "needs_power" is a required row field (kindspec.py:1059). True matters at devices.py:3404 (power gone -> who is let out) and
  economy.py:599/1531. My answer: True (as the dynamo's row), because the crown is what drives her.

## 2. Conflicts between the design files, and my answer
| conflict | answer |
|---|---|
| CLIENT 6.24 drum along x, 6.0 row anchor at stall 0; LAYOUT puts the anchor at the far east end and the drum along local z | LAYOUT/code win: section 1 |
| CLIENT's drum r 1.0, axle y -0.55: rises 0.45 m over the floor, no silhouette, stools stick out | bigger half-sunk drum + standing ribs: design.md 2 |
| CLIENT sp = .45*w/.9 for the gait | feet tied to the paddles by `u`; sp stays only as `speed` for the crowd's fallback |
| CONTROLS: jam offered while "turning"; F6: only with nobody on the stair | F6 wins: trap=True; an empty drum still turns idle on the crown's drive when the hive has power (design.md 4) |
| ECONOMY modes climb/resist/stumble/slump/despair | I add `knock` (they hear but cannot see each other: knocking on the rib). A deviation to report; drop it if a table test objects |
| budget: design row 8 near / 3 far draws / 14k triangles; hero tier 14 / 4 / 30k (kinds_common.js TIER_BUDGET) | aim for the design row's draws, allow up to ~24k triangles [guess], state it in `budget` |

## 3. Measured or computed numbers
- [read] Her body: 32 px tall, s = height/32 m a px. 1.67 m: thigh = shin 6 px (0.313 m), leg 12 px, shoulder over the floor 1.174, arm to grip
  .481, eye 1.47; at 1.50 / 1.92 m see devkit/06_look.md 2.5.
- [read] G9 envelope as measured: hip fore-aft difference <= 0.9, hips -0.6..2.4, knees -2.45..0.05, hipLZ/RZ within 0.08, spineX+chestX+lean >= -0.75.
- [sum] Drum (local frame): axle x -0.35, y 0.05; paddle tips R 1.28, core 1.08; she stands ~34 deg up the near flank: feet at x 0.71,
  y 0.77 -> body_at = her cell centre 0.29 m forward and 0.77 m up. Rail 0.5 m in front of her and 1.1 m over her feet: x 0.21, y 1.87. Head top
  ~2.45 for 1.67 m, ~2.7 for 1.92 m. Crown socket y ~2.95. Spine overhead y 3.2-3.6. Footprint height is 4.0 m.
- [sum] 36 paddles, drum speed w/3: clunks 12*w/(2 PI) a second as CLIENT asks (1.72/s at w 0.9), rise ~0.185 m and run ~0.125 m a step, hip
  difference ~0.86. 30 paddles would pass 0.9.
- [sum] Gears true to the numbers: 36-tooth end ring -> 12-tooth pinion at w -> 12:10 bevel -> shaft at 1.2 w; equals 1.6 tq when w = (4/3) tq
  (w 0.9 at tq 0.675). Two stairs on one shaft: over-running clutch, each drum at its own w, the shaft at the line's tq.

## 4. Not looked at
fx.js:562 (hollow_jam drawing), biomech.js 768-970, client_arch.md 1, 2, 3.1, 3.9, 7, 10.5, 11, background.py, alloc.py:2641-2700, cantor.note, hollowstand.py
430-514, the suites' per-kind sections of registry (215+), panel, minds2, captive_mind, controls_fuzz, chores. The devkit handbook sections 01-05 did not exist yet.
