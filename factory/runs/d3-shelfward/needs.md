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

## Repair round, Dec 23 (after the merge of factory-next edca05be)
Settled since: 3 and 4 (one lock a place: shelfward's tumblers now raise one grille), 5 (phrase), 6 (nobody pregnant is taken: G4 green), 7 (a bit field in st.jam), 11's HOLD_KINDS half if the suite says so (report.md has the last run).
Still open: 2 (heat in one long step) - the row's exertion is .085 (was .1) and its warmth .9 (was 1.0) now, which makes it rarer (steps of 900 s and more kill 1 of 6 profiles, none at 600 s or less); it does not close it, for any kind. devices.lethal_step's own comment says the halls clamp the temperature; the clamp still comes after the step.

14. **A kind cannot bar one of its places.** devices.free_slot, put, put_record, _free_places and the Cantor's snapshot know empty and reserved, not "this grille is jammed". `dev['res']` does not serve: background._sweep lifts every
    reservation without a move behind it, each full beat. shelfward now offers `slot_ok(hive, dev, slot, sm=None) -> bool` and nobody asks it yet. Proposed: those five ask `getattr(kind, "slot_ok", None)`. Until then the kind repairs it afterwards
    (`_move_on`: a woman set down behind a jammed grille is led to the next sound niche, or walks out).
15. **tests/test_hollow_registry.py "a clean import" is red for every live kind whose mind has events** (d2-orchard and d6-mindseye read the same): kindspec._event imports `life.mind` for EMOTIONS, which brings in sentient.core and sentient.life. Green on plain
    factory-next only because no such kind is live there. Proposed: allow those five modules in the test, or keep a frozen copy of the names in kindspec with a check that they agree.
16. **tests/test_hollow_chores.py, section K, takes no kind with service rows**: "no row, the device's middle" counts any named job as a failure (10 named here: job `water`; d2-orchard: 114). Proposed: leave out the jobs `KIND.service` names.
    Its second line measures a named job too: the arm swings up from rest through a point 7-14 cm behind the pick box's front face, still 20 cm in front of the grille; the settled hand is clear of the box. chores.js's swing, for named points without a cap (H.cap 9).
17. **person.js, long skirts sitting on the floor** (floorSit's own pose, any kind): the skirt's forward clamp (1.6) lets the knees poke 17-29 cm through a long skirt. shelfward's lying poses keep their knees low enough for it; the seated ones share the fault with v1.
18. **Hair and braids of a woman who lies down** hang through what she lies on (up to 31 cm), in v1's berth too.
19. **URGENT, alloc.rest_for: a hive without a Shelf Ward cannot rest the women of its looms and dynamos.** `plan.rest` holds the non-distressing holding kinds of the whole REGISTRY (today shelfward alone: the berth is `distressing`), not those the hive has built.
    For a source kind harsher than the ward (loom, dynamo) `rest_for` is ("shelfward",), so the `or plan.holding` behind it never runs, and with no ward in the hive a finished session has no destination: she stays in the machine past her end.
    Repro: `A.plan_of().rest_for("dynamo")`. It begins the day shelfward is live, at any exertion of its row. Proposed: where rest_for is used, fall back to plan.holding when none of its kinds stands in the hive (or put the berth behind the ward in the list).
    shelfward keeps its exertion above .08 so that the other machines keep their fallback; its own check `_resting` guards that. When the allocator is mended the row may go down to .05, which the heat (2) would like.
20. test_hollow_cantor2 "purity" is red for the same reason as 15 (kindspec brings life.mind in).
