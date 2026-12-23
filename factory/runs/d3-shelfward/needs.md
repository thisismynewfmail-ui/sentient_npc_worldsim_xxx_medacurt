# d3-shelfward: needs and findings for the coordinator

## For everyone
0. **Look at your panel sheet's LOAD ON HER and the slot cards**: a rested woman must not read CRITICAL. If your kind has a reading named like a load input (temp, hunger, thirst...), give `toll={...}` in Controls (item 9).
1. **fp/wp28 (origin/claude/bold-tesla-5qkxg2-wip/wp28) must not be merged into factory-next as it stands.** Its history contains
   merges of the owner's `main` / `the-breeder` line: commit 3fcfc27 adds sentient/sim/breeder.py, breeder_cfg.py, web/js/breeder*.js
   (a machine of forced reproduction) and rewrites tracked .pyc files. That is outside decisions.md's content boundaries 1, 2 and 5
   (nothing sexual or reproductive, neutral poses) for anything that ships with the Hollow. factory-next (f43b66c) does not contain it.
   Proposed: take only WP-28's own commits onto a clean branch from factory-next. Found while reading; nothing was changed.

   (Update: LESSONS.md of 09:50 settles it: wp28-b2 is the package. Closed.)

## Framework
2. **devices.py `lethal_step` / `_body`: one long body step can still kill by heat.** The comment says the core temperature cannot reach its lethal line
   because the halls clamp it before and after every step; the clamp after the step comes too late when a single step is several game hours long
   (Body.tick adds net * 0.0147 a game hour and `_check_death` runs inside it). Reproduction: the controls fuzz, kind shelfward, 12 walks of 30 steps, seed 1523358903
   (tests/test_hollow_controls_fuzz.py run seed of the kind): "a body died in a shelfward despite the vital floor (hyperthermia)".
   Fix proposed: pass `band=(lo, hi)` in env and clamp inside Body.tick, or run steps longer than one game hour in slices in `_body`.
3. **test_hollow_controls_fuzz.py `way_out` / `sec_prefix` / `arg_for`**: a release sequence whose step is a glyph lock's verb can never be driven (arg_for guesses
   the glyphs at random). shelfward's `out` sequence therefore starts with a step that needs no glyphs (`prise`), and the lock answers that step beside it.
4. **panel.py locks**: a lock on a slot has one pattern and one open state a device (lockrt key = device + lock id), not one a place as CONTROLS 4.1.3 reads. shelfward makes that its
   mechanism (one key bar a tier). An `on="slot"` verb is always refused on an empty place, so `jam_open` is a device verb that takes the first empty niche.

5. **tests/test_hollow_kind.py (fp/wp31r) U4 and "phrase"/"tap" rows**: a kind whose `mind.events` has a row "phrase" (shelfward, inmost, ...) is red: "'phrase' of mind.events never reached anyone". The mind takes `ah["phrase_ev"]`
   itself (captive_mind `_heard`) and uses the kind's row there; the runner counts only the words Kind.tick returns. Proposed: in the stage's recorder also wrap `captive_mind._heard` (or count `cm["heard"]`).
   shelfward keeps the row (it is what makes her look up and trust the voice); its own check `_board` proves the words arrive.
6. **devices.put / put_record do not ask `takeable`** (content boundary 3: no pregnant woman is ever taken). On factory-next + fp/wp23 the runner's G4 is red for every kind: "a pregnant woman is refused by put: None", "... put_record: None"
   (tree: `git merge-tree fp/d3-shelfward fp/wp23`, `test_hollow_kind.py --kind shelfward`). wp23 guards the castes and the crown only. Proposed: in `put`, when `not n.d.get("taken")`, and in `put_record`, return "she is not to be taken" unless `takeable`.
   Should be fixed before any world is made with the factory on.
7. **economy.running** reads any truthy `st.jam` as a stopped machine; shelfward's `st.jam` is ten bits, a niche each. Settled inside the kind (`eco_units`); the framework's readers of `running` for heat and draw still see it as stopped while a niche is jammed.
8. **A chore row that `needs` water** cannot be done when it is needed: the water line is what is dry, and `logistics._free` keeps the reserve. shelfward's "water" chore therefore has `needs` {} (the Drone gathers it).
9. **panel**: ten slot cards say CRITICAL for a kind without `toll=` in its Controls whose PM.IN has a "temp": `c.v["temp"]` finds the kind's own reading (here the floor's 18 C) before her body's. Others whose panel_math inputs share a name with a reading of
   theirs (temp, hunger, thirst, energy) should give `toll={"temp": "vit.temp", ...}`. Found by looking at the panel sheet; no gate catches it.
10. (settled here, for everyone) **Never `Object.create(dev.u)` for a part's own values**: V8 then keeps the device's shared record as a prototype, and the manager's `_updateDev` and `KindBatch.set` allocate 2 kB a frame for ALL devices.
    The client gate shows it as "that scene, every kind in it: 2207 bytes a frame" while your own file reads 0. Write `{ uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: ..., ... }`.
11. **tests/test_hollow_factory_client.py, two checks are red for every live kind with a pose or several places**: it imports `./hollow/poses.js`, which registers no kind's pose ("every holding kind's pose is in HOLD_KINDS": shelfward), and N-5b counts exactly 40 cases (v1's), 44 with one more kind.
    Proposed: import `./hollow/poses_all.js`; expect `4 x the live holding kinds`. Proved: with just those two edits on a scratch copy the whole suite is green with shelfward live (logs/104019_12201).
12. **tests/test_hollow_kind.py has no `--world` yet** (its own help names it; argparse refuses it): the real-session gate of shelfward has not run.
13. **test_hollow_cantor2.py A12** reads 3.02 ms against 3.0 (2.89 on plain factory-next, same machine, minutes apart): on the line, a loaded machine. Not proven to be only load: one more live kind is one more kind to weigh.
