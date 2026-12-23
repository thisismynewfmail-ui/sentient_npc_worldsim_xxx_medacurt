# d5-censer: notes of the first builder (main machine, Dec 23, 09:10-09:50 UTC)

State: reading, one measuring script, a design, and draft/breath_core.py (the breath rules, self-checked). No test suite was
run, nothing rendered or committed; fp/d5-censer is still f43b66c = factory-next. Checked against that commit. "MEASURED" = I ran it; "READ" = I read the code; everything
in design.md is a proposal.

## 1. MEASURED: where the Censer really hangs (columns.py -> columns_output.txt; seed 1234, 3 sizes x 5 doctrines)

| | gallery south `shelf_s` | gallery north `shelf_n` | deep pens `pens_d1` |
|---|---|---|---|
| console a, facing f, stand | (2,-14,46) f1 E, (3,-14,46) | (2,-14,22) f1 E, (3,-14,22) | (-11,-14,33) f3 W, (-12,-14,33) |
| hang | (4,-8,50) | (4,-8,14) | (-16,-11,34) |
| g.h = hang - a, WORLD axes | (2,6,4) | (2,6,-8) | (-5,3,1) |
| the same in the device's local frame (-z = where it faces) | (4,6,-2) | (-8,6,-2) | (-1,3,-5) |
| ceiling underside | y -5: 3 m above hang, 9 m over the floor | same | y -10: 1 m above hang, only 4 m over the floor |
| free round the hang axis | 3 cells each side in x at y -12/-11 (catwalk slab and rail), more above and below; long and open in z | same | walk is z 33..34 only: wall at z 32, the pens' bars at z 35 up to y -12; open over the bars at y -11 |
| over the console | free to the vault; catwalk slab/rail right behind it at x 1 | same | 3 m headroom |

How many stand: small 1 (south); medium and large 2 (labor, archive, choir: a third growth slot) or 3 (harvest, transport).
World -> local: x = hx*cos - hz*sin, z = hx*sin + hz*cos, yaw = -f*PI/2 (as D._toLocal). So the gallery aisle runs along
local x, the pens' walk along local z: the swing must follow a different local axis in each.

## 2. Conflicts between the design files, and my answer

- layout.md says the pens' console is at z 37; hive2/spots.py:195-203 puts it at z 33. The code is what stands: use 33.
- CLIENT 6.4 hangs 1.6 m of chain and a 2.4 m urn from g.h. In the galleries that floats 3 m under the vault, held by
  nothing; in the deep pens (h.y 3) its bottom is 1 m BELOW the floor. Answer: two variants and a chain root at the real
  ceiling (h.y + 3 gallery, h.y + 1 pens).
- ECONOMY's row eats resin 0.25 "a breath"; the ledger reads a rate as per GAME HOUR. See trap S1.
- crack noise: ECONOMY 0.1, CONTROLS 0.5 'crack'. CONTROLS owns the panel: 0.5.
- CLIENT calls the service `breath`; the job (WP-23, chores.js JOBS) is `breathe`. Use `breathe`.
- CLIENT budget 8 draws near / 3 far / 10k triangles; the class maximum the tests enforce for a fixture is 10 / 4 / 14k.
- Integration wins over ECONOMY where they differ.

## 3. Traps, server (READ)

- S1 economy.workers(): a running slotless fixture counts 1.0 for everything it makes and eats, so without a hook it makes
  calm all day and eats 0.25 resin an hour. Define Kind.eco_units(hive, dev, res, occ): calm 1.0 only while a breath's haze
  stands, else 0.0; resin 0.0 (the refill draws it). It gets no `now`: read a flag kept in dev["proc"].
- S2 body sedation is the MAX of its effects, not a sum. dev_cradle.sedate() finds its own entry by magnitude (1e-6), so
  every new strength adds an entry: use a few fixed strengths and unsedate() the others.
- S3 consciousness loses 0.8 x sedation (life/body.py:547) and comes back at 0.05 a second: 0.35 leaves at most 0.72.
- S4 ambient rec["haze"] is a list of halls that ambient KEEPs (ambient.py:71): add your hall, remove only your own. The
  row needs amb.adds or Kind.amb is never called. The word "haze" forces no mode and lowers no fear: you do the x0.7.
- S5 the deck's disquiet is the max st.dq of ALL devices (ambient.py:184), yours included; scanned every 5 clock s.
- S6 economy.sabotage "stop" sets st.on False and proc.stopped and raises no alarm (the panel does).
  stock_spoil:resin:all takes from the hive's bank, up to the row's stores.resin (6).
- S7 take_loot hush_resin takes whole units from dev["tray"]["resin"] first, then the bank above its reserve; the verb runs
  a dry run first.
- S8 `restart` is the hive's hand only (devices.hive_hand). A fixture's row must have no body, session or mind.
- S9 the monotone monitor undoes a player act that raises any exposure, vital, flag or dial. Raising the threshold must
  only ever mean fewer breaths.
- S10 runner U8: one 1200 s step must equal 1200 one-second steps within 0.01 on st, proc numbers and trays. Use closed
  forms of the time since the breath began, never "per call" counts. U5: every hollow_* fx the module names must be sent.
- S11 runs/wp23/interface.md section 6: `breathe` is a row of OURS (keeper, st.dq >= 0.6, w 0.8, dur 4, needs {}, fn
  "breathe", unseen_h 0.5); take nid=None: a Keeper who sees a frantic woman asks with her id. Return True only when it breathed.
- S12 names are checked: no sound word in a label without "(what you hear)"; spec <= 16 KB; no "held" tab on a fixture.

## 4. Traps, client (READ)

- C1 beacons and pick boxes are fixed per kind and cannot follow g.h; atOf(dev, out, D) can (world middle).
- C2 variant(dev) sees only dev (use dev.g.h); geometry, warm-up and batches go per kind:variant.
- C3 parts() is merged with position/normal/uv only: anything that needs aT/aW/aR/aK (SWAY tines, BREATHE ribs) is built
  in build() or at module scope with mergeX.
- C4 no combined shader variants: only the program forms already in use (bone+SWAY and bone+BREATHE exist).
- C5 no THREE object or typed array made in frame(); heap <= 256 bytes a frame; glow through glowStep (<= 0.2 a frame).
- C6 broken devices get no frame() call; L1 runs it every third frame with the gathered dt.
- C7 onFx goes to the nearest device within 4 m of its middle or anchor that has onFx, and `v` can be null: send
  hollow_haze at the hang point and set atOf, or the console is what is matched.
- C8 fx.js plays the exhale for every hollow_haze, `on: 0` too (needs.md).
- C9 bmat FLUIDS has no resin palette: use CLIENT 6.4's c0 .45 .3 .6 / c1 .7 .55 .35 yourself.

## 5. Known reds that are not ours

test_hollow_aliens.py (seed 777 sections 2 and 5; seed 4242 section 8), test_hollow_captive_mind.py's 30 s mode check,
test_hollow_plan_msg.py's stamp queue check (now and then), test_display_stand.py under load, test_hollow_capsule_place.py.

## 6. Not read or not checked

The gallery tool's anchorY/hangs/tileOf and whether demo.g is carried; client_arch 3.6, 3.11-3.12, 5.3, 7, 8, 10.2, 10.5,
11.1; panel_text.py; logistics.py; hollowstand.py; what d3-shelfward publishes as st.dq; rows of U-E for a kind whose
makes/eats come by event; whether sedation can be kept for a woman out of the world.
