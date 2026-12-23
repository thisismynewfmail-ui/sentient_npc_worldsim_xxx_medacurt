# From the coordinator, Dec 23 09:58 (the device builders' finds in the runner's interface; read, not run)
1. `Bed.release` / `Bed.act` answer a glyph argument with `[0]*n` (`an_arg`): a pattern lock is never solved by the generic "panel" way out. For a verb that is a `Lock.verb` use `panel.lock_answer(hive, dev, lock, epoch)` (d3-shelfward 3).
2. U2 needs a way to say that a med field moves only on some visits (the Thorn: plasma on press visits, titre by a closed form over days): a bed profile or `REACH` named by the kind's own tests file for U2's woman (d4-thorn).
3. PROFILES has no woman with a fracture or a wound (the Arbour): one profile with a hurt limb (d2-arbour 7).
4. `makes.medicine` is a stock, `study.medicine` a knowledge value: be sure U-E measures the stock (d2-arbour 8).

## 10:02 UTC
- d5-murmur 1: `Her.set(hope=...)` / `.pin(hope=...)` sets her FEELING; the Murmur's and the Consoler's will FLAG is called `hope` too, so U-W cannot pin it. In `pin()` and in U-W a name that is one of the kind's will flags (`KS.field(kind, "mind")["will"].values()`) goes to `ah` first;
  `feel_hope=` for the feeling. Until then d5-murmur writes `her.ah` itself.
- The stubs are in `factory-next` now (4bf2378, your half one's commit 162b2b1): run your runner over all 47 (`--all`), a stub must pass or say plainly that it is a stub.
# From the coordinator (10:32 UTC): what the 32 device builders found in the runner (all reproduced by them)
1. **`body.head_pain`** (`marks()`, `value_of()`): a derived field, so U2 fails for every row that documents it with a rate (mindseye 0.12, lattice 0.1) and U3 never checks its cap. In `marks()`: `out["body.head_pain"] = float(((j.get("parts") or {}).get("head") or {}).get("pain", 0.0) or 0.0)`.
2. **`Pan.answer(lk)` for `pins`**: hands the lock its ORIGINAL rows, which `panel_math.pins_ok` refuses by definition, so U6 reports "offered and refused" (Carillon). When `lk.ltype == "pins"`, search a grid with `PM.pins_ok(pat, grid)` (tests/kinds/carillon.py `_scramble` does it).
3. **`Her.set(hope=...)` / `.pin(hope=...)`** sets her FEELING; the Murmur's (and the Consoler's) will FLAG is also called `hope`: a name that is one of the kind's will flags goes to `ah` first; `feel_hope=` for the feeling. U-W cannot pin it otherwise.
4. **`fx_names`** (U5) takes `hollow_where` (n.d) and `hollow_cm` (the mind's record) for effects "never sent": only strings passed as a kind to a broadcast, or add both to FRAMEWORK_FX.
5. N-5b in the client suite and "live kinds" expectations: done by wp31s (3da8272, merged into factory-next 66dabc8). Merge factory-next when it suits you.
6. The runner's second half (events, yields, chores, moods, `--world`) is waited for by all eight machines: deliver it in steps (a line in runs/wp31r/READY.md with the sha for each step that is green), I merge each into factory-next at once.
7. (10:40, more finds) **U4 `phrase` / `tap` "never reached anyone"** for every kind with such a row (yoke, lattice, lavage, shelfward, inmost, lexicon, somnarium): `SpyMind.tick` notes only `evs` and `rt["ev"]`, the mind makes the word itself from `ah["phrase_ev"]` / `["tap_ev"]` (captive_mind `_heard`): note those too.
8. **U5** "it makes food / tools / medicine: 0.000": a stock whose rate in the row is 0.0 (routed, not made: lexicon) is skipped. **U6** "`st.clue` is new": open the panel first, then take the first state (or leave `clue` out).
9. `Bed.meet(["body.blood_loss", ">=", 0.1])` sets 0.9 of the maximum and reads 0.09999999999999998: a hair below the bound. `let_out("transfer")` says "hive_gen2 places no spinneret" though a founded hive has three.
10. **U9** counts the framework's own record I/O of the release: only what the kind itself adds counts (d3-lavage). A machine that rests or stands still is legal for a while: judge a kind's making over a whole session.
11. **G4** (nobody pregnant, `takeable`): the doors get their check from kitd (0a); keep the test as it is.
12. (10:46) The proven fix for U4 `phrase`/`tap` (mind chapter's author, `runs/devkit/scratch/mind/`): in `tests/kinds/__init__.py:168` add `+ [x[:-3] for x in ("phrase_ev", "tap_ev") if isinstance(ah.get(x), str)]` to that loop. At least 11 kinds need it: please commit it FIRST and write one line into `runs/wp31r/READY.md`.
13. `runs/devkit/demo/mind/check_mind.py` (32 planted faults, 1 s) is worth taking into the per-kind runner as its mind section, or call it from there: decide, but do not let two lists of rules drift apart.
14. (11:00, from bloom, thorn, consoler, ignition, tally, carillon) `REACH["woman"]` (or a `PROFILE`): a kind says which woman its first hour is about (the Bloom's donor 48 h after a tonic). The hive's open chores are DONE while goods are counted (the Wright's `cut` brings the flask to the tray). A med field that is a dictionary
    (`med.calls`) reads as the sum of its numbers. U-E compares with the kind's own `eco_units` where it has one (calm factor). A `pins` lock is answered by a grid that `panel_math.pins_ok` accepts. The panel stand-in sends `hdev_find` (patch: `F/farm/d3-tally/runner_find.patch.py`), or verbs of find rows are "offered in no state".
    `do_chore` does the common service as chores.py does. `--world` is named in the head and missing in the parser: 14 finished kinds wait for it.

## 12:18 UTC, from the handbook's economy author (measured at eaddeb0; proofs in runs/devkit/scratch/economy/, run like its demo)
A. **`rates()` reads the rate of a whole machine too low** (tests/test_hollow_kind.py:1620, 1639): it looks for row x places even where `eco_units` answers 1, never finds it and then averages 38 h with the handovers in them. That alone makes the Yoke red (-8.9 %) and Galvanic's heat (-2.2 %); given row x 1 both are green
   (`FIXRATES=1 v_ue_kinds.py yoke`, `v_whole_rate.py`). Ask the kind's own `eco_units` for the number of units and look for row x that number.
B. **An eat is always judged x places** (`what_it_eats` :1783, `it_drinks` :1845), also where `eco_units` is 1: Galvanic's salt and water are red only for this. Same cure.
C. d1-inmost's row: 0.125 lumen x flow (integration.md; economy_minds.md 213, 857); the runner expects 0.125 flat: red by 21 %. Its owner has a patch ready: `farm/d1-inmost/runner_rate.patch` here on this machine (F/farm/d1-inmost/); take it if it is right, or read the expected rate through the kind's `eco_signal`/flow.
D. When A to C are in, write the READY line at once (it turns five builders' reds green), before `--world` is finished.

