# WP-D6.5 mirrorhands: hand-over of the first builder (main machine, written 09:46-09:55 UTC, Dec 23)

STATE: nothing committed, no suite / gallery / tool was run. Everything below was READ in factory-next f43b66c unless it says "my decision" or "not checked". Lines drift: grep the name.
F = /tmp/claude-0/s/700943689241/scratchpad/factory. Files here: `design.md` (the machine, procedure, mind), `needs.md` (faults in shared code), `draft/` (as far as it got; UNTESTED unless its first lines say otherwise).

## Checklist
- [x] read: coordinator notes, plan 2.0 + WP-D6.5, decisions, selection, controls 4.3.8, economy R1-R8, integration rows, client_arch 5.3 / 6.30, layout 13.3; kindspec, devices (Kind hooks, _put), background.work_one, economy (mult, learn, _stale, take_loot),
      logistics.collect, growth (wear), cantor.note, alloc, chores.js, kinds_common, poses, bmat, biomech signatures, panel.py, captive_mind/klines rules, wp31r/interface.md, wp31s generator (what the stub will say)
- [ ] not read yet: ambient.py sights, tests/hollowstand.py, test_hollow_lines/words rules, audit.md lines for device packages, 06_look.md sections 3-7
- [ ] drafts tried with F/runs/devkit/demo/mind/mount.py, demo/look/check_pose.py, demo/client/run.py, demo/panel/gate.py
- [ ] stubs merged (`git merge --ff-only factory-next`), drafts laid, parts committed; suites; galleries read; live=True; owncheck; report.md, doc_delta.md, builder_report.json

## Conflicts between the design files, and my answer
1. The spool's tray key: designs say `tray.spool`; the code's key is `hands` (`dev["tray"]["hands"]`; `economy.LOOT["hand_spool"] = ("tray","hands",1.0)`; the stub has tray={"hands": 1}). `spool` is not a RESOURCE. Use `hands`.
2. posture: stub "working", model row "seated". Both are allowed by kindspec.flags (seated -> sitting, working -> working). Open; the stub wins unless a floor check says otherwise.
3. body warmth: ECONOMY R4 0.9, model row 1.0. Open.
4. "fine plate at 0.1 x crafting": in the design only. No code makes it (needs.md 2).
5. "a trade skill not yet taken" (entry): the row DSL cannot say it. `notes.<key>` is no way round: cantor.note pops every key outside its twelve NOTE_KEYS at each call, and `taken.` reads only read/voice/stage/how/hive/mark. My answer: an exit rule on
   a `dev.proc.<flag>` my kind sets when her trade is already full in the library, and a needs.md line for the entry side.
6. "+0.02 loom faults a game hour while a spoiled pattern is installed": no public call adds a fault chance. My answer: each running loom that uses a flawed pattern gets `wear += 0.02 * flaw * hours` (growth.py: at wear 1.0 the device faults, output halved, a repair chore
   opens). Deterministic and step-independent, so U8 (one 1200 s step = 1200 one-second steps) can hold. This writes another device's record: check it is acceptable before relying on it.
7. `install` happens "at the looms" (ECONOMY) but the browser's service row is `install` -> crank at the reel [0.6, 1.0, -1.0] with hand_spool. My answer: the unit takes the spool at the reel (that is the chore), its effect strings the looms.
8. The reel point against the stand: the anchor is (ax0+1, F3, -13) facing WEST, the stand (ax0+2, F3, -11): behind her and to one side, ~3.3 m from [0.6,1.0,-1.0] by my hand calculation. chores.js watches (does not work) a named point more than FAR_OUT 0.4 m past the arm's
   reach. Put the reel's crank and the service point on the stand's side of the bench, or the wright will only stand and look. NOT CHECKED in a picture (gallery cell 12 shows it).
9. client_arch 5.3's pose: the case keys on hold.m 'resist' for "her quiet errors", but her mode `spoil` maps to hold.m `defiant`: key on both. The carve line's sawtooth `(a*0.7)%1` jumps once a cycle: use a smooth stroke.
10. Gallery / suite options of plan 2.0 #7 (`--kind` for people / factory_client, `--kinds` for shaders) are ignored by the tools (06_look.md section 3): use check_pose.py and demo/client/run.py.

## The economy it plugs into
- `ECO.put(hive,"hands",..)` returns 0 without a sub. The library grows only by `ECO.learn(hive,"hands",amount,sub=skill)` (0..1, returns the level). `learn` writes no statistics: count it with `ECO._stat(eco,"made","hands",amt)` or U-E / U5 will not see it (how the runner's `bed.made("hands")` reads
  a knowledge key is unknown: its code had not landed).
- `economy.mult` (~1073): looms read study.hands["crafting"], other kinds ["medicine"], x (1 + 0.3 v), directly from study: a pattern works without any install.
- `_stale(.., "hands")` (~3782) lowers EVERY hands[skill] by 0.25 and tags stock:hands. tests/test_hollow_economy.py 752-758 pins 0.4 -> 0.15 for crafting.
- take_loot hand_spool takes 1 whole from dev["tray"]["hands"]; it does not lower hands[skill].
- logistics.put / collect carry only stocks (RIDES): `hands` is KNOWLEDGE, so the kind fills its own tray and its own `collect` hook empties it.
- `ECO.rate(hive,dev)` = min satisfaction x power factor x dev["mx"]; 0 in SHED for shed <= 2 (this row: shed 1).

## The framework
- background.work_one calls `work(H,hive,dev,dtc,now)` FIRST, then `bg` for every woman out of the world: in `work` her sm["med"] still has the values of the step's start. Production must be a closed form over [t0,t1], ended by her end_t and by strain reaching 0.4.
- tick runs once a real second in the world (dtc = clock seconds). 1 game hour = 50 clock s; 1 game day = 1200.
- `ah["end_t"]` may only be lowered: DV.lower_end. Rest and warm must not lengthen her stay.
- Chore hook: `fn(H, hive, dev, by, **kw)`, refuse unless `devices.hive_hand(H, hive, by)`, done only when it returns True. Unseen fallback after `unseen_h` with by="hive".
- `st["on"]` is the switch, never "somebody works here". Only the row's st keys (sk, rec, scr, rest) + GENERIC_ST are published; private state goes in dev["proc"], a place's in dev["proc"]["s"][slot].
- KEEP med_drift False: a kind with False gets dev_cradle.drift even while held.
- Only MED_DEFAULTS keys, `body.<field>`, `ah.<name>` may stand in the row's `med`.
- A live=True holding row must declare EVERY field (STRICT + STRICT_HOLDING), recovery and passage included.

## Her trade
NPC skills: n.skills / n.d["skills"]; out of the world the index mirror has none (npcs.py _summary ~454): derive from life/persona.py PROF_SKILL[sm["prof"]] (32-45) and her age (main skill = 0.25 + min(0.6, 0.025 (age-14)) + 0.15 conscientiousness).
sk: 0 weave (weaver, dyer, default crafting), 1 carve (carpenter, fletcher, building/woodcutting/smithing), 2 knead (cooking, potter), 3 stitch (tailor, tanner), 4 set (medicine), 5 strings (music); -1 only in hx (resting). Library keys the economy reads: crafting, medicine, cooking.

## Client and pose
- Class standard: <= 9 draws / 14k tris near, <= 4 / 40 % far; the kind's own budget 6 / 2 / 6k. Static verts 20k, far 6k. frame() <= 0.05 ms, no allocation (a number passed to a call V8 does not inline is a new heap number: write into scratch vectors as KIND.loom does).
- bmat variant SKIN moves up to 24 rigid pieces in ONE draw (uBones[24], pieces keyed by aK): the way to do the machine's articulated copy-hands. GROW (uGrow against aT) can wind the reel.
- Her feet hang over the floor on a 0.48 stool: give her a ribbed foot rail 0.22-0.29 m under the seat, z -0.30..-0.45 (06_look 2.5). Long skirt +-0.39 wide and to z +0.31: no arm rests, no back below y 0.38.
- Reach from the shoulder: 0.43 m at 1.50 m tall, 0.48 at 1.67, 0.55 at 1.92. The sleeves run z -0.25..-0.95 at y 1.0, x +-0.17: measure where a short woman's hands end before fixing the sleeve's mouth.
- `o.lean` > 0 leans her BACK (06_look 1.2 #1). No wrist joint: all hand motion is elbow and shoulder.
- Light rule: glow <= 0.2 a frame through glowStep, pulses <= 2 Hz through pulseStep.
- What the wp31s stub registers: `export default stubKind('mirrorhands', {shape:'stool', deck:3, tier:'standard', slots:1, pose:'mirrorhands'})`, aggregator kinds_engine.js; test_hollow_factory_client.py 140 pins ("mirrorhands","stool","engine","standard",1).

## Reading aids that work without stubs
`F/runs/devkit/demo/mind/mount.py`: mount("mirrorhands", tree=WT, draft="<this folder>/draft") loads the draft row/dev/klines with the REAL imports, without writing into the tree. F/runs/wp31s/{gen_stubs,stub_data}.py: exactly what the stub will contain.
