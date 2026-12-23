# WP-D6.2 mimic: the builder's working notes (checklist, what I read, findings, traps)

State (Dec 23, 09:40 UTC): nothing committed on fp/d6-mimic; no repository file touched; no test, gallery or owncheck run yet. All below comes from READING the code at factory-next f43b66c
(line numbers are that commit's) unless it says "proven". Whoever takes over: check what you rely on.

## Checklist
- [x] read: coordinator notes, EARLY_START, plan 2.0/4/5/9, decisions, CONTROLS 4.1.9, CLIENT 6.9/5.3, integration rows, ECONOMY rows, LAYOUT rows
- [x] read: kindspec.py, devices.py, dev_memory.py, panel.py, captive_mind.py, economy.py, beat2.py, alloc.py (entry/fit), bmat.js, poses.js, kinds_common.js, devices.js manager + memory/echo/berth
- [ ] design.md
- [ ] needs.md
- [ ] drafts in draft/ (kspec, dev, klines, tests, kind js, pose js, docs)
- [ ] stubs landed -> fast-forward
- [ ] kspec row + st keys -> procedure + bg -> panel -> mind + words -> own checks -> model -> pose -> pictures -> page
- [ ] gates 1-10 of plan 2.0; live=True; report.md, doc_delta.md, builder_report.json, owncheck

## The package in one place (all sections read)
- Row (stubs, wp31s/stub_data.py): block 493 `mimic` "Mimic Glass", shape stool, rgb (40,60,58), light 4, deck 1, hall atelier, tier C, 1 slot, 1 to hold, pose seated, class standard, aggregator kinds_fold.js; alien
  ("Zheisk-Esk", "the glass that learns faces"); free_label "Open the cuffs"; st {rec .05, cov 0, dim .25, spoil 0, mask 0, clue 0}; draw .01, idle 0, shed 1, makes {mimic .06}, eats {lexicon 0}, tray {mimic 1}.
- CONTROLS 4.1.9 (controls.md 1227-1270): tabs held machine hive tamper looks; overload allowed (needs it empty). Header gauge `reel`; held: `face` face, `blank` meter, `session` meter; machine: `masks` list, `drum` lamp.
  One-way dial `booth` "Booth light" (device, hive 1, limit .2, step .1, down only). Verbs: cover care device "Cover the glass" (occ, not covered: "It is covered."); wipe sabotage device "Wipe the reel" (reel > 0: "The reel
  is blank.", found +.05); veil release slot "Lift the veil"; free release slot "Open the cuffs" (veil up: "Lift the veil first.", freed +.35); catch loot device "Catch the reel" (a reel on the drum: "No reel on the drum.").
  Sequence `out` "Free her" veil > free. Lock `drum` timing, per device, "The drum's turn", period 2.4 s, press at its dimmest (phase .5 +- .22), wrong: snaps back (noise .1), 3 tries, shut 30 s, input verb catch.
  Looks tint "Glass tint" #203830; presets Hive #203830, Smoke #303030, Sea #183048. Exposure held_s. Load = .5 booth + .5 (0 if covered). Logs reel "A reel for {mask}", spoiled "{name} spoiled the reel".
- integration 3.6: looting the reel also raises THAT Mask's tell by .1; wipe `stale:reel` (study.mimic -.06); chores collect (reel; drone/wright w .9 dur 4 unseen 2 gh) + repair regrow service; the Mask's `seat` is a candidate,
  not a chore, drawn as its own `sit`. Browser: crank at [.5, 1.0, -1.6].
- ECONOMY: +.06 a gh, `blank` x(1 - .6 blank), `spoil`: that Mask's tell +.1 instead; sessions 2 gh -> niche "recorded"; warmth .9, exertion .05, fed; touches both forearms pressure .12; entry rested + a Mask at the glass + her
  town a Mask's target; fit .4 + .6 mind; need mimic .5 per Mask going out in 2 days; study.mimic decays .05 a game day; a Mask's tell x(1 - .4 mimic), a town's suspicion growth x(1 - .25 mimic).
- CLIENT 6.9: box x -1..1, y 0..2, z -3..0; oval frame 1.2 x 2.0 at z -.9; drum cradle at z -1.6 (cylinder r .25, .8 long, about x); veil 40 filaments .3 x .4 m at .11 m, never nearer than .08; drum .4 rec rad/s; spoil breaks the
  spiral into dashes; cov: a chitin shutter over 1 s; dim: seams x .3; sigil "an oval of glass with a fine veil of vertical lines"; HEAD scale .6; standin on talk / off watch, mix silence .15 listen .2.
- LAYOUT deck1.py 134-137: booths at z 3/5/7 (2 m apart: at most about 1 m half width), facing EAST; a real hollow_glass pane 3 high fills the cell 1 m in front of her (56, y, z); the Mask's seat cell (57, F1, z) = 2 m in front,
  on the record as dev["mask_seat"].

## Findings (facts of the code that shape the kind)
1. **Nobody reads study.mimic.** grep: no code in the tell, the lure or the town's suspicion reads it, nothing decays any `study` value. The pay-off the brief asks for has no reader yet -> needs.md (hooks.percept / hooks.appearance,
   alien_actions.willingness ~2888, town_watch._saw_mask ~891, economy._settle for the decay).
2. **A Mask's tell today = 1 - integrity** (`n.d["hollow"]["mask"]["integrity"]`; out of the world `sm["mask_i"]`, copied back by on_activate). `hooks.percept` gives pc["mask"], `hooks.appearance` 1 - integrity * .85,
   willingness - .6 tell, `_saw_mask` rate. AA.MASK_DAY = .12 a game day in town; `_worn` = integrity < .5 (needs a new face from the Skin Vat, spending hive["faces"]). So "that Mask's tell +.1" = integrity -= .1 in the world, sm
   mask_i -= .1 out of it: everything that reads the tell today follows, and her will costs the hive a face when it falls under .5.
3. Masks: male NPC, n.d["hollow"] caste "mask", form "mask" while worn; index sm["hcaste"] == "mask", sm["mask_i"], sm["hhome"]; units hive["units"], H.units_of(hive, "mask"); lure missions hive["missions"] kind "lure" (state wait
   out work back). cantor.levels_of counts masks_2d; target_towns = bool(hive["known"]).
4. ECO.LOOT["mimic_reel"] = ("tray", "mimic", 1.0): the reel lives in dev["tray"]["mimic"]; a sabotage effect `stale:reel` zeroes that tray and lowers study.mimic by .06.
5. panel_math has IN["mimic"] = {booth, covered FLAG, idle FLAG}; load 0 if idle else .5 booth + .5 (0 if covered). The toll wants sources for covered and idle.
6. After a timing lock is OPENED its input verb is refused ("lock_open") until the hive re-keys it (panel.rekey): the reel can only be caught again after a re-key. The kind must re-key the drum when a new reel starts.
7. panel._act_kept: a care verb may not RAISE an `st` key unless the row's `harsh` says it goes "down": cov and dim (raised by the kind acts cover and booth) need harsh = {"on": "up", "cov": "down", "dim": "down"} (to prove by running).
8. st["on"] is the hive's SWITCH (devkit demo), never "somebody works here".
9. The kind's body law must be one closed form shared by tick (med_of) and bg (sm_med), never rounded; production in work() for everybody through ECO.made + ECO.rate; collect = LG.collect + LG.gullet_put.

## Traps
- `_pick_mode` treats a mode NAMED "talk" as "engaged with the player": captive_mind `if rt.get("cm") == "talk" and not eng: rt["re"] = 0.0` -> it re-chooses at every tick. The design names our mode `talk [speak]`: name it otherwise
  (`answer`, hold.m speak). To prove by running; then needs.md "For everyone".
- class "resisting" must be declared for `blank` and `spoil` (hold.m "defiant" is not in RESISTING by itself).
- Pose cases: helpers take constants only (V8 boxes numbers otherwise); nothing allocated per frame.
- A light changes at most .2 a frame, pulses at most +-22 % at most 2 Hz.
- Commit messages end with the two attribution lines; every commit signed.

## Where I stopped reading (still useful to read)
chores.js / standins.js / fx.js / widgets.js; tests/test_hollow_factory_client.py and test_hollow_people.py (what they assert of a kind); the two gallery tools; CONTROLS 2-3; ECONOMY 7.3-7.7; CLIENT 2-4, 10, 11; audit.md; the
handbook sections 01-06 (being written); runs/wp23 and wp28 interface.md (not there yet); fp/wp21b's dev_cradle.py, dev_frame.py, dev_memory.py.

## Hand-over (first builder, 09:51 UTC; the package goes on on helper machine 2)
Files here: `design.md` (the machine, the chain, verbs, modes, open questions with answers), `needs.md` (4 points + one line for everyone), `draft/` and `draft/try_mount.py` (loads the drafts over factory-next through the devkit's
mount.py; last output in `draft/mount_out.txt`).
What was RUN: only try_mount.py. The row `kspec/mimic.py` passed kindspec's validator and `klines/mimic.py` the words' loader (no line over 110 characters). See mount_out.txt for whether dev_mimic.py loads too.
What was NOT run: any suite, the word scan (tests/test_hollow_words.py, test_hollow_lines.py), the panel gate, any procedure of dev_mimic.py, any picture. dev_mimic.py is a first sketch: treat every method as untested.
Not started: kind_mimic.js, pose_mimic.js, tests/kinds/mimic.py, docs page.
Known weak spots of dev_mimic.py:
- med is {}: the framework's exertion .05 moves her body; the kind moves nothing (so U2 has nothing to document). My first try `med={"energy": ...}` was refused: the field is spelled `body.energy`.
- `mask_at` for a Mask in the world trusts a distance to dev["mask_seat"]; WP-23's `seat` does not exist yet (needs.md 3), so without it no recording ever starts in a near hive.
- ECO.learn in work(): check that economy's settle does not ALSO book the row's `mimic` make (double gain), and that made() is right for a knowledge key.
- collect: LG.collect on a tray key that is no stock (`mimic`) is unverified; so is the reel's name reaching the item `mimic_reel`.
- the drum lock is never re-keyed (needs.md 4): a second reel cannot be caught yet.
- `proc.up` (veil lifted) has no `st` key, so the browser cannot see it (design.md 6c).
- "wrong" is kept in her hold in the world (`ah`) and in dev["proc"] out of it: carry it across on_activate / on_deactivate or keep it in proc only.
- vals()["face"] is a constant placeholder: it must read her real expression and will.
- the entry rule is a guess (`med.strain < 0.4` = "rested"); compare with kindspec's own `rested` before relying on it.
- the toll needs `idle` and `covered` as sources (vals has both); check the row against panel_math IN["mimic"].
Exit rule: `shelfward` is the niche kind's key; unknown to factory-next until the stubs land, so confirm the name check when they do.
