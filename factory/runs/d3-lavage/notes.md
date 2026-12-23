# WP-D3.5 lavage: the first builder's hand-over (main machine, 09:50 UTC, base f43b66c)

State: reading done, NOTHING committed, nothing run (no suite, no gallery). What is marked (read) was read in the code at f43b66c; what is marked (idea) is a proposal, not checked by any run.

## Checklist
- [x] coordinator notes, EARLY_START, plan section + 2.0 + 4 + 5 + 9 + App C, decisions, selection, controls 4.1.6, client 6.0/6.0b/6.6/5.3/5.5/10/11, layout 4.4/8.x, integration 2.x/3.x, audit B1/B4/F4/F8/2.1#1
- [x] the code read: kindspec, devices (hooks, session clock, held update, put/release), background, economy, alloc/cantor lavage refs, panel API, captive_mind loaders, biomech, bmat, devices.js, kinds_common, standins, poses, chores, fx
- [ ] everything else (see design.md; draft/ as far as it got)

## Facts of the place (read: hive2/deck1.py:158-177, spots.py:206-215, tests/kinds/specs.json on fp/wp31r)
- long: a [60,-14,25], f 2 (SOUTH), stand [58,-14,25], hall lavage_lane, path z 25..44 (20 cells), fp [59,-14,26,61,-9,44], var "long". The hall's own BONE pillars stand at x 59 and 61, z 28,30,..,42 (8 arches), y -14..-9.
- short (large hives' second one): a [4,-14,37], f 2, stand [2,-14,37], hall shelf_s, path z 37..45 (9 cells), fp [3,-14,38,5,-11,44], var "short"; pillars x 3 and 5, z 38,40,42,44 (4 arches), y -14..-11.
- In the device's frame (facing -z): arches of "long" at local z = -(3+2k), k 0..7; of "short" at -1,-3,-5,-7; the solid pillar blocks fill local |x| 0.5..1.5, so the free lane is about 1 m wide at every arch.
  CLIENT 6.6 assumed 16 m and arches at z = -1-2k: the layout wins (N-5b). Read tile.g.var / g.len, never a constant.
- No spec has `sc`: the static seats come from body_at at make. The client puts the model's origin at g.ax (centroid of the 4 body frames) minus the KIND's `origin` turned by the facing. So KIND.origin must equal the LOCAL centroid of
  the 4 static seat frames, or the model stands beside its arches. With seats at local z = -2s the centroid is z = -3.
- hall lavage_lane: vault x 58..62, z 24..45, 6 high at the sides, 7 mid. z 24 is a free apron cell behind the anchor. Counts (1,1,2) by size.

## Conflicts between the design files and my answer
1. Name: "Sseithl-Rau, the cleansing walk" (selection A8) over controls.md's older translation, which also breaks the word gate.
2. CLIENT's walker formula p_s = clamp(d - 2s) assumes four who step on together. The women are put in one by one, so each slot needs her own entry mark. My answer (idea): private marks in dev["proc"], published as one extra st key `o`
   ([4] metres, changes only at a put), p_s = (d - o_s) mod 24 clamped to the lane, a new entry mark = max(d, last mark + 2 m) so nobody walks into another. The stub's `st` lacks `o`: needs a line in needs.md and a row change.
3. `tread` shader has NO uScale (CLIENT 6.6 names one) and draws slats and chevrons, not scales. My answer (idea): real scale plates merged in one mesh, its group slid along z by (travel mod pitch) under toothed end rollers: no per-plate work.
4. `vent` has effect "stop" (st.on False) in the grammar, while its text says the arches go on breathing plain warm air. Answer (idea): vent sets an own private flag via the do_ verb; no hygiene / infect gain until a Wright's restart. Decide
   whether the floor still moves: with st.on False it cannot (ECO.running).
5. "a ward's miasma down": there is no miasma target anywhere in the code. Document it as not built, or ask WP-27/32.
6. Eight plain biomech.ribArch cost 44,352 tris near / 13,200 far (test_hollow_biomech lavageArch: 5544 / 1650 per arch), 217 % of CLIENT's 20k. Class limit hero: 14/4 draws, 30000 tris, 32000 static verts, 6000 far verts, far <= 0.4 near.
   Use a lower q for the arches or own rib bands (ribBand) on the hall's pillars.

## Traps (read in the code)
- Session kind is "pass": session_s = path length / 0.5 m/s + margin (20 m: 40 s; 9 m: 18 s). `ah["end_t"]` is set at put and only ever lowered (devices.lower_end). The `halt` verb and the `floor` dial must lower it to the projected
  finish at the HIVE's rate (0.5), else the panel's held_s forecast shows harm. Worked example: tests/test_hollow_panel.py class Walk (scale_session, exit_t, apply="scale_session").
- Past end_t `ease` runs instead of `tick`; HELD_BOUND 0.5 gh later the restraint opens. An eased pass counts as complete.
- Entry rule: `body.hygiene < 0.35` is False out of the world (LESSONS 3), so also name the newcomer without a body clause (held_h small). alloc places newcomers here only through place_one(why="intake"); wants come from `makes` and we make
  nothing. manager.first_station knows v1 kinds only. Nobody in code sends a foul woman from a niche to the lavage: look at the other kinds' exits, else tell WP-32.
- Exit rules are judged for "sess" and "done" alike: one that holds from the start takes her out at once. Use an ah.<done> flag.
- Her body is not on the index: out of the world, hygiene can only be written at her session's end (one record read + one write through background.io, pattern Devices._mend_record), and in catch_up when she comes back: never both.
- `_pin` holds n.pos to ah["at"] every tick: a moving hold must update ah["at"] (and yaw) in tick.
- `touches`: ("r_forearm","pressure",0.1) for the loop. Session end word goes through session_done -> CANTOR.note.
- Economy: draw 0.004, idle 0, shed 2, eats torque (below 0.3 the floor stops), heat 0.01. test_hollow_economy.py:962 expects ("B","","torque power heat"). NO water line, stock or tray at all.
- body.py: hygiene starts 0.9 and falls 0.012 x (1+exertion) a gh; `infect` grows only on open wounds.
- Client: hx key `sp` never reaches a stand-in (BASE_HOLD): make the pose's speed a function of an own extra (e.g. hold.mv). `carried: true` + slotFrame in WORLD coordinates for a walking hold.
- bmat program budget 31 of 32: only existing PROGRAM_FORMS; lit instanced with colours is not one.
- Word gate: any file with "lavage" in its path is scanned whole: strings, docstrings, comments, docs. Refused stems: mist, damp, wet, soak, sheen, drip, rins-; also "lustre", "cool" in lines, "strip" as a word in anything a player reads (the
  layout name "strip4" passes). Say "warm, dry vapour, absorbed and gone".
- mind: `stop` is no shared SPEC mode: own spec row + hm "resist" + class "resisting". walk, whisper, endure, panic are shared. PLAIN_WORDS["walk"] says "walking the wheel": WORDS must override every mode.
- fx: hollow_vent already draws a dry puff and hisses, hollow_jam already draws bone dust and grinds (fx.js): onFx only adds to the machine.

## Numbers from the designs (gathered)
v 0..0.6 step 0.02, d 0..24 step 0.1, vap and ht 0..1 step 0.25, jam, n 0..4. Vapour 34-38 C (hive 35), warm air 45 C x0.6..: player cap 0.89 = 40 C. Floor hive 0.5, player only down to 0.2. Hygiene +0.55 a pass to 0.95. halt: care. vent found
+0.03. jam +0.10, noise 0.6, empty floor only. catch: all four, +0.35 + 0.10 each, hold 1 s, floor halted first. free +0.35 halted first. Load = 0.6 floor/0.5 + 0.4 max(0, air_c-40)/5 (panel_math lavage).
Floor stops 3 s for `stop`, for a fall, for standing still 3 s, for consciousness < 0.6; the loop slackens, nobody is dragged.
