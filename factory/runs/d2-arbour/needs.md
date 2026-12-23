# d2-arbour: what I need from files I do not own

## For everyone
- `KIND.origin` must equal the centroid of the kind's seats: the server places the tile by it (`g.ax`). A model drawn round another origin sits beside its own places.

## Items (file; what; how to see it; proposed fix)
(as of factory-next d6a9bea; the first three stand between this kind and live)
1. `fp/nopreg` is not in factory-next: runner G4 "a pregnant woman is refused by put / put_record" is red. A content boundary: it must land before this kind goes live. Tried in a scratch tree with nopreg: green.
2. `kindspec.recovery_for(need, gen)` never looks at a kind's `gen`, so a live arbour (`gen=(2,)`) enters the generation-1 order and `devices.RECOVERY`. Fix, tried and green: `if not SPECS[k]["live"] or gen not in SPECS[k]["gen"]: continue`. Orchard and Somnarium will meet the same.
3. `tools/dump_kindspec.py` does not load the device modules, so its file lacks the verbs and effects compiled from `Controls`; red for every kind with a panel, live or not. Fix: import the device modules before `dump()`.
4. `tests/test_hollow_registry.py`: a filled kind with `live=False` is called "a stub" and is red. While 1-3 are open neither setting is green.
5. `tests/test_hollow_kind.py` U-W has no REACH hook: it plays the hour with unhurt women, so a healer has nobody to mend, teaches nothing, and `hide` shows no effect. Fix: call `REACH["U-W"]` as U2 does. My own check proves the flag.
6. `tests/test_hollow_factory_client.py` N-5b: `O["n"] == 40` is pinned; one more live two-place kind makes 44 (nothing moved, no errors).
7. `tests/test_hollow_minds2.py` "no factory kind is live yet": red as soon as the arbour's module is filled.
8. `tests/test_hollow_captive_mind.py`: "every mode is reached" plays only place 0 and its own causes (`arbour.pain`, `tend`, `hide`, `chat` need a break or place 1; my check 8 reaches them). Its stand-in `Devices` has no `get`, so `Arbour.feel` is reported as an error there.
9. `tests/test_hollow_safety.py`: three of the five reds are on the base too (v1 verb lists, `sec_world`). The other two appear with this kind: "nothing undeclared changed" counts `st.clue`, written by `panel.ensure_clues` when the panel opens; the refusal count (dynamo.unjam) I have not traced.
10. `tests/test_hollow_controls_fuzz.py --kinds arbour`: the toy kinds of F-8 are not in such a run; S4 calls `ECO._fail`, which economy.py does not have.
11. Injuries and healers: only `Arbour._call` asks `failing:injury` and seats a healer (hourly). When wp28 section 5 lands, take the patient half of `_call` out. `med["inj"]` is already wp28's key and shape.
12. No gate per place: the row's `entry` holds for patient and healer alike.
13. `logistics.collect` empties a supply tray (dressings, splints) as if it were goods made.
14. `study.medicine` never fades (plan: 0.02 a day): no code does it.
15. `panel_math` clamps the arbour's cage input to 0.5 and up.
16. `tools/hollow_people_gallery.mjs` ignores `--kinds` for the holds sheet.
