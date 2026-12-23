# WP-D4.4 bellows - notes of the first builder (main machine, Dec 23, 09:10 - 09:55 UTC)

State: EARLY START only. Nothing written in the repository, nothing committed on fp/d4-bellows (HEAD = factory-next f43b66c, clean). No test, gallery or hrun was run by me. Every fact below was read in the code of
f43b66c unless it says "leaning" (a design choice of mine, not proven) or "not checked".

## Checklist
- [x] read: coordinator notes, EARLY_START, COMMON, LESSONS, decisions, plan 0-0.4 / 2.0-2.1 / D4 / 4 / 5 / 9 / App B-D, selection s.4, integration 2.1-2.4 + 3.1, controls 4.2.1-4.2.5, client 6.0/6.16/5.3, economy R1-R8, layout rows, wp31r/interface.md
- [x] read: devices.py, dev_frame.py, dev_cradle.py, panel.py (to ~4530), panel_math.py, economy.py, logistics.py, cantor.py (note, mend), captive_mind.py, devices.js, biomech.js, bmat.js, poses.js, kinds_common.js, kindspec.py's fields
- [ ] left to read: panel_text._check_kline (key forms of DONE/LOG), ambient.py (sight), background.py (order of work/bg, occ_of, io), devices.py state() and default body_at, growth.py UNSEEN_H/TRAY_H, alarm.py;
      client standins.js, anchors.js (BEACON, CUFFS), chores.js service rows, fx.js (is hollow_flask played?), the SOUND examples in devices.js ~1900-2180, person.js 550-620 and 1126-1435; test_hollow_factory_client / people / minds2
- [ ] design.md (first version is here), drafts (see draft/), stubs -> ff merge -> lay over -> commit; tests; pictures; live=True; report

## Files and tools worth knowing (all read)
* `ref/kinds_init.py`, `ref/specs.json`: copies of `tests/kinds/__init__.py` and its specs from branch fp/wp31r (a5982f9): the library the scenarios are written against. Interface: F/runs/wp31r/interface.md.
* `F/runs/devkit/demo/mind/mount.py`: `mount("bellows", tree=<checkout>, draft=<this folder>/draft)` puts the draft's row, module and klines before the tree's by the REAL imports without writing into it: the
  server drafts can be run before the stubs land. `demo/mind/run_demo.py` shows how a kind's mind is proven (modes reached, events, will factor, lines drawn).
* `F/runs/devkit/demo/panel/gate.py --kind bellows --tree <worktree> [--walks 30] [--only table,verbs,words,size,offers,walks,prefix,uexp,care,browser]` (light, ~30 s) judges one kind's panel with the suites' own functions.
* `F/runs/devkit/demo/{economy/demo_kind.py, server/dev_demo.py, panel/dev_demo.py}`: complete worked kinds. `demo/look/check_pose.py` (pose gate + the room each body part takes: use it to size bed and sleeves).
  `demo/client/run.py --kind bellows --tree <worktree>` (budget, triangles, NaN, light rule, allocation, reads = st keys).
* `F/runs/devkit/06_look.md` landed 09:41 (pose, pictures, art direction): read before the model.

## The stub's identity (from F/runs/wp31s/stub_data.py + gen_stubs.py)
block id 500 "Ichor Bellows" carpet rgb (60,80,60) light 4; deck (2,) hall ("lower_ward","sanguine"); slots 1; pose "bellows"; free_label "Open the four limb latches"; draw .005 idle 0 shed 3;
makes {"ichor": 35.0, "lumen": 0.23} eats {"water": 0.04} stores {"ichor": 300.0} heat .005 mult ("rhythm","perfusion","anatomy") tray {"ichor": 6};
st {"wv": 0.1, "pr": 0.1, "fl": 0.05, "punct": 0, "back": 0} (NO "on" key: see trap 3); body {"posture": "lying"}; doctrine wants harvest 1.3.
Client stub: shape carpet, deck 2, tier row, slots 1, pose bellows.

## Conflicts between the design files, and my answer
1. **Where the bed lies.** CLIENT 6.0/6.16 draws the bed centred on the anchor (seat z 0.05, crown z +1.2). The generator (hive2/deck2.py) gives the anchor cell (the HEAD) plus one foot cell IN the facing direction's back, 3 high;
   `KIND.berth` is the model to follow: bed z +0.5 (head, toward the aisle) .. -1.5 (feet), seat about [0, .62, -.126, PI] (Berth.body_at: k = .5 - .22*height; -.126 at 1.7 m). The crown therefore stands INSIDE the anchor
   cell (z about +.2..+.45), above and behind her head, not at +1.2. The client's `seats` must equal the server's `body_at` (tile g.sc) within .02 m / .02 rad. Runner's layout for the kind:
   {"a":[63,-25,31],"deck":2,"f":2,"fp":[63,-25,31,63,-23,32],"hall":"sanguine","slots":1,"stand":[64,-25,31]}.
2. **Six flasks, not CLIENT's five**: integration's tray 6, stores 300 ml, vial 50 ml, session cap 300 ml agree on six of 50 ml; one full session fills the crown exactly. `Wd.bars` "Flasks" has six bars.
3. **Beacon / work light**: CLIENT's beacon [0,1.25,1.2,.9,'ichor'] moves with the crown (z ~ +.35).
4. **registry47_model.json** (tests/test_hollow_cantor2.py uses it) has cap_h 8.5, exit ONLY to ("orchard",), med thirst {"in": .04, "cap": .7}, fit apt ledger.plasma 1.0. integration 2.x adds "then cradle, berth" as fallbacks:
   write exit ("orchard","cradle","berth"). In that model the exit reads `ah.ml >= 300`: the kind must keep `ah["ml"]` (ichor ml this session) or use another path; keep it equal to the slot's ichor_ml.
5. **Thirst.** The row says +0.04 a gh; the body's own tick already adds 0.04 a gh and the drip gives it back (eats water .04): net 0 with water. The framework clamps a fed captive's thirst at .45, so the .7 stop
   (selection, CONTROLS' mark) is a defensive rule that never fires in play; keep it (the panel's mark and the row name it).
6. **CONTROLS' alarm levels win** over ECONOMY R7's 0.1 (plan's note).

## Traps (file:line where I noted it)
1. `ECO.sabotage(... "stock_spoil:ichor:tray")` only zeroes `dev["tray"]["ichor"]`; it does NOT debit the bank. `"stock_spoil:ichor:150"` takes min(stock,150) from the bank, stat `spoiled`. So `do_backflush` must debit
   the crown's own ml from the bank itself (through ECO.sabotage with the amount, not by writing the stock).
2. `logistics.FLUIDS = ("haem","ichor","gel")` go by vein straight into the bank: `logistics.put` ignores an ichor tray and `logistics.collect` returns None for a tray holding only ichor. The `collect` chore needs the kind's OWN fn.
3. `st.on` is the SWITCH ("the procedure runs"), never "somebody works here"; `ECO.running(dev)` is false when `st.on` is present and falsy, when `dev["on"]` is False, jammed, broken. The stub declares no `on`: check in
   devices.state() how a kind without `st.on` is shown stopped before adding `harsh={"on": "up"}`.
4. `economy._adapt` puts only the V1_ADAPT kinds' makes: the Bellows must `ECO.put` its own ichor AND lumen. The settle draws the eats (water .04 x units x h; order vine, palate, galvanic, lung, bellows, orchard; stops at
   the 15 % reserve) and writes `dev["sat"]["water"]`; `eco_units(hive, dev, res, occ)` is the kind's hook to weigh both.
5. `tests/kinds` beds: `bed.far` calls `k.work` THEN `k.bg` a step. Making in work() and drawing from her in bg() disagree when a cap is reached inside a long step (U8). Do both in ONE closed form (leaning "Option A" in design.md).
6. `kind.exit_t` + `keep_ends`: the Bellows is a GOAL session (300 ml): anything that slows or stops the draw must FIRST lower her end to where the hive's own pace would have ended it (`DV.lower_end`), or the monitor refuses the act
   (I-MS: no session end later). Pattern in demo/panel/dev_demo.py (`keep_ends`, `scale_session`, `emergency`).
7. `exposure` must equal what `tick` then does over min(1 gh, horizon) within 10 % (or .01) for draw_ml, strain, thirst, ... (tests/test_hollow_controls_fuzz.py:1012 EXP_MEASURE; `plasma_ml` and `pressure` are not measured there but
   the monitor compares them). U-EXP calls `k.tick` alone (no body tick): thirst must be reported as what tick() itself adds. The occupant there has `ah["end_t"]` = now + 4 gh.
8. `P.horizon_s(H, hive, dev, slot, k, n, sm)` = min(end_t, exit_t) - now. `held_s` / `held_after` come from the framework; never report them.
9. panel_math: `IN["bellows"]` = press (1,.3,1), wave (1,.3,1), power, ml (0..300), end_t, now, stopped FLAG. load = 0 if stopped else max(wave*power_f(power), press*wave); proj = {"rate", "squeeze": press*wave, "head": ml +
   min(35*rate*h_left, 300-ml)}; power_f(P) = clamp(P/0.6). `ml` and `stopped` must come from vals or `toll={...}`.
10. `beat2.drift_and_escapes` (and manager._hive_beat) drift the med of every captive whose kind has no `med_drift=True`. If the Bellows says med_drift=True it must call `drift(med, h, OUT_BODY)` (bg: `drift(sm med, h)`) itself.
    OUT a game day: plasma -.25 (= -.0104 a gh), strain -.2, hoarse -.2, hush -.15, bone +.05. `med.plasma` +.024 a gh is the NET: draw .0344 a gh and drift .0104 back, or med_drift with a fixed net. Check U2 (10 %).
11. body.tick: `target_bp = 118 - max(0, blood_loss-.15)*260 - sed*15 + adrenaline*15`: systolic < 95 needs a blood loss over ~.24, which the Bellows never makes (its bladder is .03): the systolic stop fires for a woman who
    comes in already drained (the runner's profile `drained`). Out of the world there is no sys_bp: reckon it from the blood clock with the same formula.
12. dev_frame/dev_cradle helpers: `settle`, `fresher`, `mirror`, `blood_now`, `blood_mark`, `stamp`, `drift`, `every`, `fx`, `tell`, `shown`, `unseen`. In the world the blood is `n.body.blood`; out of it the blood clock med["bl"], ["bl_t"].
13. The hive's ichor target is in cantor `_targets`: 100 + 60 a Bloom; it reads no wound (F1(6)): only test it, never touch it. `mend_rate()` is x1.6 only while ichor lies above `_ichor_floor(hive)`; `mend()` draws only that surplus.
14. Word rules: no girl/lass/maiden; no word beginning lust.., breed, womb, ovar, fertil, pregnan, seduc; no "strip" in any form, no caul, no birth words, no MODERN words (okay, yeah, gonna, cool...), no "*". Lines <= 110 chars, >= 4 pairs a key.
15. A closed-form rule is never rounded before use; round only what is stored for show.

## Client facts (read; not tried)
* An INSTANCED BREATHE membrane is NOT among bmat's PROGRAM_FORMS (31 of at most 32 programs in use): use `membF instc`, `membF+BREATHE mesh`, `flesh+BREATHE mesh`, `flesh+PERI mesh`, `bone+SKIN mesh` (uBones[24], aK), `chitin inst`,
  `fluid mesh|inst`, `glassF mesh`, `vein mesh`, `glow mesh|inst|instc`.
* BREATHE: p += n * aW * uAmp * (uK > 0 ? sin(uPh - aT*uK) : sin(uPh)): with aT running limb-long the wave travels along the limb by itself in one mesh a limb.
* fluid uMode 0 discards aT > uLevel + .012: one merged geometry with aT = (i + heightFraction)/6 and uLevel = fl fills six flasks one after another in ONE draw (idea, not tried).
* `D._cuffPoints(m, v)` -> 4 {pos, quat, r} (wrists, ankles); `D._flex(n, seg, radial, mat, dv, parent)` for the capillaries; `D._memb`, `D._nearGroup`, `D._farGeo`; shared living geometry goes into `D.S.g.<name>`.
* frame() runs three times slower far away; no allocation; glows change <= .2 a frame; pulses <= 2 Hz +-22 %.
* G9: |hipLZ|,|hipRZ| <= .08, hipLX/RX <= 1.7 lying, |hipLX-hipRX| <= .9, kn -2.45..0.05, shLZ -.7..0.2, shRZ -.2..0.7, shLX/RX -.6..2.6.
* person lying: head toward the facing, `root.position.y = lie*(hipsD/2 + hipsZ + .1)*S`, hips at H*.09 along.
* Tests that name the kind already: tests/test_hollow_factory_client.py:136 ("bellows","carpet","works","row",1); test_hollow_shaders.py:173; test_hollow_economy.py:972; test_hollow_panel_math.py 78, 92-93, 153, 252-255, 274.

## Drafts so far (draft/, 09:51 UTC) - what is proven and what is not
* `kspec/bellows.py`: complete row, NOT validated by kindspec yet. Open: the restart chore's `when` (I wrote dev.st.wv <= 0; look for the right path of a stopped device without `st.on`), `effects` keys, `harsh` on wv/pr,
  `cap_vol` key name ("ichor" in registry47, "ml" at the frame), exit path `ah.ml`, `med.draw_h` >= 24 as entry rule.
* `dev_bellows.py`: procedure draft (place record, one closed form `run`, bladder `fill`, tick/bg/ease/catch_up, give_back, exit_t, keep_ends, emergency, work, restart, collect). PARSES, NOT RUN. Missing (skeletons written after this note, all unrun): vals, vitals, snap, exposure,
  every do_<verb>, controls, scores, feel, body_text. Doubts: b.thirst in tick (does the body's own tick or this one give the .04? U-EXP runs tick alone); `fill` is linear with two speeds: check it is step-size independent when the rate
  changes inside a bg step; `on_free` resets every slot (one slot: fine); sum of all crowns <= bank (only this bed's is clamped).
* `klines/bellows.py`: all keys, lengths and uniqueness checked with a small script; NOT run through test_hollow_lines.py's word lists.
* `pose_bellows.js`: check_pose.py ran: all limits, the flinch and the crowd agreement pass; 2 failures left: no `checks(T)` of its own, and 32 bytes a call allocated (the `h` number path: write the arithmetic out). Full output:
  pose_check.txt. The room she takes at 1.67 m (x right, y up from the pose's origin, z back; HEAD AT -z): head+hair x +-.37 y -.23...47 z -1.24..-.31; torso x +-.27 y -.04...36 z -.86..-.14; upper arms x +-.50 y 0...31 z -.81..-.32;
  forearms+hands x +-.53 y 0...32 z -.53..-.12; shins+feet x +-.23 y .03...38 z .09...50; skirt x +-.39. 1.92 m: arms to x +-.61, head to z -1.43, feet to z .57.
  -> bed at least 1.25 wide at the arms or open there (the sleeves' hoops stand OUTSIDE the bed's pad, carried by its ribs); a sleeve's inner radius about .1 round forearm and upper arm; shins lie close together: one double hoop
  frame for both shins or two narrow ones (inner radius ~.1, centres x +-.11).
* Still nothing drafted: kind_bellows.js, tests/kinds/bellows.py, docs page.
