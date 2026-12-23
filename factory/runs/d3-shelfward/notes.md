# WP-D3.3 shelfward - the first builder's notes (main machine, 09:10-09:53 UTC Dec 23)

State: reading done, NOTHING run (no suite, no gallery), nothing committed, the worktree is clean at f43b66c. What follows was READ in the code (file:line), not measured, unless it says so.
Companions here: `needs.md` (faults in shared code), `design.md` (the organism, the procedure, the verbs, the mind), `draft/` (whatever got written; untested unless a line at its top says otherwise).

## 1. Siting: the niche pitch is 2 m, not 1 (the design files disagree with the generator; the generator wins)
* `sentient/hollow/hive2/deck1.py:235-313` (layout 4.8) and `fp/wp31r:tests/kinds/specs.json`: niches 1 wide, 2 high, 2 deep at z = 36, 38 .. 54 (south) / 6, 8 .. 24 (north), 1 m of solid wall between them; tiers 3 m apart
  vertically. CLIENT 6.3's numbers (x 0..9, "partitions 0.06 thick", service row `[i,1.0,-0.8]`, `spouts` at [9.7,0.2,0.2]) are for a 1 m pitch: take the idea, not the numbers.
* Spec `w0`: a [-2,-14,44], f 1, stand [-1,-14,44], fp [-3,-14,36,-2,-13,54], sc [[-2,-14,36,1] .. [-2,-14,54,1]], tier 0. `e0`: a [10,-14,44], f 3. `w1`/`e1`: tier 1, y -11.
* The anchor is the FRONT cell of the 5th niche (index 4); `sc` = each niche's front cell; the deep cell lies behind it.
* Room for the model: catwalk slabs of the tier above lie at y 2..3 (relative) against the wall, so on lower tiers everything visible must stay in y 0..2. Wall face at local z -0.5, back wall z +1.5, walkers' cell
  centre at z -1.0: relief may stand out to about z -0.72. The gallery's end wall holds the grille-board console (a `hollow_socket` part of the gallery's FIRST tier device).
* Local frame: `dev.yaw = -f*PI/2`, local -z faces out; x' = ox + x cos + z sin, z' = oz - x sin + z cos. West wall (f 1): niche i at local x = (i-4)*2 (-8..10). East wall (f 3): x = -(i-4)*2 (8..-10): mirrored order.
* ONE model fits both walls, no variant: draw niche centres at x = -8,-6 .. 10; `seats` = [(s-4)*2, 0.06, 0.5, 0]; `origin` = the seats' centroid [1, 0.06, 0.5]; the server's `g.ax` (centroid of sc, world axes) then shifts the
  model right on both walls, and the client test's rule "drawn where it is without g; seats = the server's body frames at every facing" holds. In `frame` take slot s's local x from `dev.g.sc[s]` (cached when `dev.g` changes;
  fallback: the seats), because on the east wall slot 0 is at the other end.
* Server `body_at` must give the same frames for a dev WITHOUT `sc` (`{"a":[0,0,0],"f":f,"kind":k}`): body 0.5 m inward of the front cell's centre, y +0.06. Check `devices.Kind.body_at`; override in dev_shelfward if needed.

## 2. Power and the wind (the package's heart)
* `needs_power` must be False: `economy.py`'s comments and the stand-in `tests/test_hollow_economy.py:853` (`shed=4, needs_power=False, st={"w":0.1}, makes={"mainspring":0.004}`) say `power_fail` never opens it, its springs do.
  `power_fail` releases the occupants of `needs_power` kinds only.
* So the kind's own `work` does it: while `ECO.band(hive,dev)=="failed"` the wind falls 0.1 a game hour; at 0 (or `bled`) every grille fails open (all `g` bits) and everyone is let go with why "power"
  (`H.devices.release(n,"power")`, `release_record(nid,"power")`). U8 (`bg`+`work` in one 1200 s step = 1200 one-second steps, within 0.01) wants CLOSED FORMS with clamps and the event at its own clock time.
* The settle never integrates `mainspring`: `work` must. `line_zero:mainspring@dev:0` sets `st["w"]=0` and holds it at 0 every settle until `mend` (generic `service` chore, or `ECO.mend`).
* Candidate law: w' = 0.004*M (women moving, each x (1 - still flag)) - a slip growing with the still share (0.02*(1 - M/N)); exact 0.004 a woman when all move (U-E's 2 %).
* `let_out_cold`/`_cold_out` also let the ward out when the cells are dry and the dark deck is cold; `_dark_pass` moves a dark deck's women after 0.25 gh.
* Shelfward is in `COMFORT_KINDS` (`economy.py:122`): its floor lamps draw `heat` x n as care power while deck heat < 0.7.

## 3. Traps
* `ECO.running(dev)` is False whenever `st.get("jam")` is truthy; our `jam` is a 10-bit mask, so ONE jammed niche makes the whole tier "not running" (needs.md 2). Provide `eco_units`; do not use `running` for the wind.
* Slot locks are not per place in panel.py (needs.md 1).
* `Bed.release`/`Bed.act` in fp/wp31r answer a glyph argument with zeros (needs.md 3).
* `onFx` reaches a kind only for an fx within 4 m of `dev.mid` or the anchor; the tier is 19 m long: send every fx of the kind AT THE ANCHOR with the niche in its data, or the far niches' moments are lost.
* `panel_math` inputs: pass `held_for`, not `held_s`. It already has shelfward's inputs (temp, hunger, thirst, lamp) and `proj -> {air: lamp}`: `panel_math.py:427,524,699`, `panel_math.js:282,362,430`.
* `tests/test_hollow_cantor2.py:1214` expects `A.exposure(MODEL["shelfward"]) == {}`.
* `Controls`: widget types vitals/log/find/slotmap/dial/seq/lock/button may not be declared raw. `whisper` = a `Wd.list` (cols who/what, max 8) with src `fn:whispers` reading `Devices.say` (deque of 8 `{t,name,key}`).
* A care verb may not raise an `st` value unless it is declared gentle in the row's `harsh`: `harsh={"on":"up","sp":"down","lamp":"down"}` (sp and lamp going UP are kind).
* Names with a harm word are refused by panel.py (HARM_WORDS: start, restart, resume, unjam, increase, raise, more, faster, harder ...) for care/info verbs: "Raise the grille" is a RELEASE label (allowed; re-check at registration).
* `shelfward` is in NO_OVERLOAD. `free` with a `when` needs a slot release sequence that ends in `free` (I-OUT). `Lock(sigil="sigil")` sets that verb's `opens`; it must have `needs="sigil"`. `draws` come from the care reserve.
* `alarm.found` pops `dev["sab"][verb]` and re-keys forced locks. Free's fx: first woman +0.35 (declare it), each later one MASS_ALARM 0.10.
* `needs_power=False`, capacity kind, session `{"kind":"hold"}` = `store_kinds()`. Pose `shelfward`. care False, distressing True (F/runs/wp31s/stub_data.py: pose note "free in her niche: sitting on its floor with her knees drawn up
  (lying down, or standing at the grille, comes with the kind)").
* Generic `st` keys (`GENERIC_ST`): on, fault, broken, gr, clue. `st0(dev)` must give exactly the row's keys: `{"g":0,"w":0.1,"sp":0,"lamp":0.25,"dq":0.1,"bled":0,"jam":0,"clue":0}` (stub_data.py).
* Words: `cool`, `okay`, `girl(s)`, any `strip`, `scar`, `mark` (the|a|its|their mark) are refused in lines; `thigh`, `caress`, `kiss`, `flirt` too; never the Lavage's name in one string with wet/damp/mist/drip/rinse/soak/sheen.
* Pose registration line must be `export {} from './pose_shelfward.js';` (06_look.md 1.1). Joint signs there (2.3): a bent knee is NEGATIVE, slumping forward is NEGATIVE, `o.lean > 0` leans her BACK.
* Known reds that are not ours: test_hollow_aliens.py seeds 777 (2, 5) and 4242 (8); test_hollow_captive_mind.py's 30 s mode check; test_hollow_plan_msg.py sec_place; test_display_stand.py guard/wall under load and its browser half;
  test_hollow_capsule_place.py. Until wp30 lands a v2 hive in a real world runs v1's beat: proofs run on `tests/hollowstand.py`.

## 4. The client contract in short (devices.js 2130-4040 read completely)
* `parts(q, variant)` -> `{base:{chitin,bone,flesh,sinew,metal,resin,throat,glow}}` (lists of geometries; q 1 near, 0.45 far when `far:true`); batched when `batch:true` (families chitin, bone, flesh, metal, sinew, throat, resin, cart, glow).
* `build(D,dev,v)`: `v={grp,att,own,statics,nears,membs,gdv}`; `D._mesh(geo,mat,dv,parent)`, `D._inst(geo,mat,dv,n,parent,colors)`, `D._farGeo`, `D._nearGroup`; shared `D.S.g`, `D.S.m`, `D.S.m.mv('flesh','PERI')`. What a device makes itself goes into `v.own`.
* `frame(D,dev,v,f)`: `f={dt,dt0,t,full,tier,occ,cam,tend}`; `dev.slots[s]` = the live entity or null; `dev.st`, `dev.g`, `dev.pw`, `dev.look`, `dev.sm` (fixed-shape smoothed values), `dev.ph`, `dev.seed`. No allocation, no boxed numbers.
* Budgets (`kinds_common.js`): row tier: 7 draws near, 4 far (2 when batched), 8,000 triangles near INCLUDING the batch's, far <= 40 % of near (rounded up), static verts <= 20,000 near / 6,000 far; crowd 20; frame <= 0.05 ms; 0 objects and
  <= 256 B a frame. The test builds every kind occupied / empty / broken / growing / dormant / faulty and WITHOUT `g`.
* Light rule: no watched glow (uI, uGlowI, uInner) moves more than 0.25 a frame, pulses <= 2 Hz: `glowTo`, `glowStep`, `pulseStep` of kinds_common.
* `glyph` material: an InstancedMesh of quads with an instance colour: red = token/255, green = strength; `uTw` 0 for a lock's clue. `flesh+PERI` wants aT/aW (biomech `ribTube` gives them) and `uBT,uBA,uBW`.
* `LIT` materials are drawn two-sided; the bone material ages by itself (creases, trails), chitin carries a seam glow through `uGlowI`.
* Stand-ins: CLIENT 6.3's row; beacons and sound there too. LOD row {build 72, full 40, any 80, crowd 14}, budget {draws 5, drawsFar 2, tris 8000}.

## 5. The kind-check library (fp/wp31r a5982f9, tests/kinds/__init__.py; F/runs/wp31r/interface.md): gates that shape the design
U1 st0 = the row's st; U2 every body/med field moved is declared in `med` (within 10 %/0.005); U3 the worst woman lives two days; U4 every `mind.events` word comes at least once with its effect; U5 every `hollow_*` fx named is sent and played;
U6 every verb offered in some state, does something, refused with nothing changed otherwise; U7 `snap` same keys always, never `k m sg sa ey at f s`; U8 closed forms; U9 at most one record write at a session's end; U-E makes/eats at the row's
rates within 2 %; U-W each will flag at 1.0 vs 0.0 changes what the device does, `mind.reads[flag]` in the form `x (1 - 0.35 flag)` within 5 %, `mind.bg` constants act out of the world; U-C chores open on `when`, refuse without needs, are done by
their caste, refuse the player's hand, and happen unseen after `unseen_h`; U-M every mode reached and has words. A chore's hook: `fn(H, hive, dev, by=by)`, truthy or a changed dev = done.

## 6. Checklist for whoever carries on
- [x] coordinator notes, EARLY_START, decisions, plan 0-0.4 / 2.0 / D3 / 4-5 / 9; selection, controls 4.1.3, client_arch 6.3 + 5.3, integration 1-3, 9-12
- [x] kindspec, devices (server), panel declarations, economy, alarm, captive_mind, social, ambient, captive_lines' loader; devices.js manager, kinds_common, biomech 1-330 + generator list, bmat (all), client test
- [ ] still unread: a v1 kind's client code (devices.js 215-2200), poses.js, standins.js, chores (fp/wp23), widgets.js slotmap/lock/list, the two galleries, growth.repair/mend path, tests/hollowstand.py, F/runs/halls/brief.md, 06_look.md from 2.6 on
- [ ] drafts laid over the stubs, identity checked, committed; own checks green; pictures read; live=True; acceptance; reports
