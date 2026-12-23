# d2-arbour: what I need from files I do not own

## For everyone
- `KIND.origin` must equal the centroid of the kind's seats: the server places the tile by it (`g.ax`). A model drawn round another origin sits beside its own places.
- A kind with two poses turns one line of `test_hollow_factory_client.py` red whatever it does (item 1).

## Items (file; what; how to see it; proposed fix)
1. `tests/test_hollow_factory_client.py`, "every holding kind's pose is in HOLD_KINDS": compares `M.pose !== sp.pose` on arrays, so `[arbour, healer]` never equals `[arbour, healer]`. Fix: compare the joined strings.
2. Same file, N-5b: `O["n"] == 40` is a pinned count; one more live kind with two places makes 44 (moved [], errs []). Fix: count from the specs.
3. `tests/test_hollow_registry.py` WILL_READS greps `ah.get("hide"`; `Arbour.teach` reads it with `KS.will` (the documented reader, R-5). Fix: accept both.
4. `kindspec.recovery_for`, `cantor` `fallback_for` / `first_station` / `staff_sources`: no generation filter, so a live factory recovery kind enters the orders of a generation-1 hive. A game fault, not only a test's: such a hive has no arbour. Fix: filter by the hive's generation. See test_hollow_registry with the row live.
5. Pins that assume no factory kind is live: registry "live_kinds(): the 14", R-10, flow_graph, the dump, the clean interpreter; minds2 "no factory kind is live yet"; safety's v1 verb tables and refusal count.
6. `tests/test_hollow_captive_mind.py` "every mode is reached" plays only place 0 and its own causes: `arbour.pain`, `tend`, `hide`, `chat` need a break, or place 1. My own check 8 (tests/kinds/arbour.py) reaches them.
7. `tests/test_hollow_safety.py` "nothing undeclared changed": opening the panel writes `st.clue` (`panel.ensure_clues`), counted as a change by the verb.
8. `tests/test_hollow_controls_fuzz.py --kinds arbour`: the toy kinds (F-8) are not in such a run; the twin world of S4 has no factory kind; it calls `ECO._fail`, which economy.py does not have.
9. `fp/nopreg` is not in factory-next: runner G4 "a pregnant woman is refused by put / put_record" is red for every kind. It is a content boundary: it must land before any factory kind is offered to the game.
10. Injuries and healers: nobody but the arbour asks `failing:injury` or seats a healer (`Arbour._call`, once an hour). When wp28 section 5 lands (it asks for the patient itself), take the patient half of `_call` out. I already keep her breaks in wp28's key `med["inj"] = {part: 0..1}` and mend from it out of the world. wp28 clears the key at 0.8, as I do.
11. No gate per place: the row's `entry` holds for patient and healer alike.
12. `logistics.collect` empties a supply tray (dressings, splints) as if it were goods made.
13. `study.medicine` never fades (plan: 0.02 a day): no code does it.
14. `panel_math` clamps the arbour's cage input to 0.5 and up.
15. `tests/test_hollow_people.py` copies a fixed list of modules (kits: copy every `pose_*.js`): it stops before any registered pose is checked.
