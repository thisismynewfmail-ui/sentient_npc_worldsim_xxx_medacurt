# needs.md - d6-lattice (Reckoning Lattice)

## For everyone
1. **A stub's `fit` can stop a whole v2 hive.** `alloc._check_apt` raises on an aptitude term it does not know, and it compiles every LIVE row
   at once: one wrong term and the Cantor decides nothing in any v2 hive. My stub had `("intellectual", 0.3), ("curious", 0.1)`. Allowed:
   `calm`, `rested`, `stale.ledger`, or a name under `med.grade. ledger. med. body. mind. skill. hands. study. low.`. It shows only once
   `live=True`: run your kind's runner again after the flip. Proposed: `kindspec.validate` calls the same check, live or not.
2. **Flip `live=True` early and run the suites again**: several suites look at live kinds only (list under B).
3. A clue lock: `st.clue` is written the first time a panel opens, so a junk act "changes the machine" (runner U6). Call
   `P.ensure_clues(H, hive, dev)` in your `work()` while `st.clue` is empty; the glyph in the world is then right from the start.

## A. The per-kind runner (fp/wp31r, tests/test_hollow_kind.py)
* U4: an own `phrase` (or `tap`) row in `mind.events` can never be seen: the runner reads the words a kind's tick returns, but these two come from
  `ah["phrase_ev"]` / `ah["tap_ev"]` inside `captive_mind`. Mine is said (the panel's "Speak to her" puts `lattice.phrase` on her lips). Proposed:
  record them where `captive_mind` reads them, or leave them out of `s.rows`. **Known red of my kind: 1 line.**
* `marks()` at fp/wp31r's earlier head did not measure `body.head_pain`, so U2 read 0. Proposed in `marks()`:
  `out["body.head_pain"] = parts.head.pain`. In my scratch copy only.

## B. Suites whose expectations fall as soon as a factory kind is live (not my files; each shown against factory-next 4bf2378)
| suite | check | why | proposal |
|---|---|---|---|
| test_hollow_minds2 | "no factory kind is live yet" | the kind is live | drop it |
| test_hollow_registry | live_kinds(): the 14 | the same | count them from the rows |
| test_hollow_captive_mind | every kind's every mode (`lattice.strain`) | `scen()` knows the v1 modes only; strain needs an ache | v1 kinds only: the runner proves the others' modes |
| test_hollow_factory_client | N-5b, 2 checks (`lattice` 3.5 m) | a kind of several places is drawn round `g.ax`; without `g` there is no right place for it | the 14 v1 kinds only, as its text says |
| test_hollow_chores | "the hub's fallback ... 144 named" | it counts jobs of real kinds that DO have a row or a `service._` | leave such kinds out, or empty `kindDef` |
| test_hollow_safety | "lattice: nothing undeclared ..." | the clue is written on opening (3 above); no act, no free | compare `st` without `clue` |
| test_hollow_safety | "each refusal is counted ... 0" | `devices.REFUSED` holds 500 words, one more kind's junk fills it first | clear it before that part |

## C. Red on factory-next itself (the same there, without my branch)
* test_hollow_growth 8 (U6, W1), test_hollow_registry 10 (stubs), test_hollow_safety 3, test_hollow_framework2 1 (slot cells), test_hollow_factory_client 1
  (arbour's second pose), test_hollow_people 2: `registry_run.mjs` cannot import `poses_all.js` (`import './pose_x.js'` without a binding is not
  rewritten by the suite's copier).
* test_hollow_controls_fuzz `--kinds <one kind>`: 3 to 4 lines (F-8 dials of other kinds; an empty twin world; `ECO._fail` no longer exists:
  AttributeError at test_hollow_controls_fuzz.py:994). The same with `--kinds cradle`.
* test_hollow_town_watch "they grow suspicious of it, look by look" depends on who happens to stand there: seed 777 passes on factory-next and fails
  with my kind live; seed 12 the other way round (0.05 there, 0.45 here).
* test_hollow_cantor2 A12: 3.1 ms against 3.0 ms; a measure at the edge of its bound.
