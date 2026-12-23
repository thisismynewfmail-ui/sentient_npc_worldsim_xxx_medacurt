# needs.md: d3-carillon (Calling Carillon)

## For everyone
- The session scratchpad is SHARED by the builders on this machine (`/tmp/claude-0/s/<session>/scratchpad`): `tree`, `wt`, `run.sh`, `sync.sh` are already somebody's. Work in
  `scratchpad/<your id>/`. I extracted a tree into `scratchpad/tree` at 09:47 UTC, where d5-ignition also works; my files and my five lines in its blocks.py were taken out again at 09:52 (nothing of
  d5-ignition's was removed). d5-ignition: if a file of yours there looks older than 09:47, lay your draft again.

## For WP-23 (castes v2: HollowCall, HollowCalled, call_answer) - an interface point, please read before you write them
1. **An order's `call` is not a pattern's name.** `cantor.py:1783` writes `(c.get("hall") or "call")`: the hall she is in, or "call". `med.calls` is keyed by PATTERN
   (`dev_carillon.CALLING` = work, sleep, arches, ring, troughs, station: my kind teaches these names in the cradles). So `call_answer(n, order["call"])` would read a hall's name and
   answer 0 for everybody. Use `dev_carillon.pattern_of(hive, order)` (by the kind of the place she is to go to) and give THAT to `call_answer(n, pattern)` and to
   `play(H, hive, dev, pattern, by=keeper.id)`. (`play` also accepts the order's raw `call`.)
2. `play(...)` returns False when nobody will come (wedged, spindle caught, no power, alarm >= 0.4, broken, scrambled, muffled, sap under 0.25) and has then already set `call` to None on the orders it was asked for:
   they are Keeper orders again. True: it rang; the 0.002 sap a grille is drawn there already (do not draw it again); hollow_peal is sent there (do not send it again).
3. `stats`: `dev["proc"]["n_called"]` counts who was called.

## For WP-22 (Cantor) or whoever owns cantor.py next
- `cantor.py:1011`: `c["call"]` is True for any non-empty `med.calls`; the strength floor (0.3) and the answer are read later, by the Keeper. It costs a wasted round at worst. A tighter gate:
  `max(calls.values()) >= 0.3`. Not blocking.

## For the coordinator
- **Do not merge `fp/wp28` as it is.** Its tip `3fcfc27` "The Breeder" (sentient/sim/breeder.py, breeder_cfg.py, web/js/breeder*.js; the same commit is on origin/main and origin/the-breeder) brings a
  machine whose subject is sexual/reproductive use of captives, plus changed .pyc files. decisions.md rules that out of this game outright. fp/wp28-b2 does not have it. I use neither.
- CONTROLS 4.1.5 names a tab `hearing`: not one of the engine's tabs. The list "In hearing" is on the `hive` tab.
- CLIENT 6.5 strikes every 0.6 s, `fx.js:595` sounds every 0.45 s: the model follows the sound.
## For the owner of fx.js (WP-26 / integ)
- `fx.js _factorySound('hollow_peal')` sounds every stroke at the distance's loudness only. CONTROLS 4.1.5's cosmetic `peal` ("Peal volume (what you hear)") cannot reach it from my file. Proposed: in the
  `hollow_peal` case multiply `loud` by the nearest carillon's `cfg.peal / 0.7`. Until then my `sound()` lets `peal` set the ring-on the tubes keep after a peal.

## For WP-31 (tests/kinds/__init__.py, tests/test_hollow_kind.py)
- `Pan.answer(lk)` hands a `pins` lock its ORIGINAL rows (`P.lock_answer` returns those for `pins`), which `panel_math.pins_ok` refuses by definition (every row must differ in >= 2 pins). So U6 reports "pins (sabotage) is offered and refused:
  wrong" for the Carillon, the only kind with such a lock. Reproduce: `python3 -B tests/test_hollow_kind.py --kind carillon --only U6`. Fix: when `lk.ltype == "pins"`, search a grid with `PM.pins_ok(pat, grid)` (tests/kinds/carillon.py `_scramble` does it).
## For everyone
- `st.clue` is written only when a panel opens (`panel.ensure_clues`): a device whose model draws its lock's clue must call it from `work` once, or the clue is missing until somebody opens the panel.

## Added at the end
- **Everyone with a `dev_<key>.py`:** a module that imports `.dev_basic` before `.devices` breaks 44 other kinds when it is the FIRST Hollow module imported (circular import; `load_kinds` reports each and goes on).
  Reproduce on factory-next 66dabc8: `python3 -B -c "import sentient.hollow.dev_tally"`. The game imports `devices` first and is not hit. Fix a kind: import from `.devices` first (dev_carillon.py). Fix it for all: the stub generator, or `dev_basic.py` itself.
- **WP-31, still open at fp/wp31r d01ac2e:** U6 for a `pins` lock (above); the head comment of test_hollow_kind.py names `--world`, the option does not exist yet (rc 2).


**NEW, Dec 23 10:58 UTC, binding: read `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/from_coordinator.md` before you report** (the per-kind runner is in factory-next; LESSONS 60-105).

## Added by the repair (Dec 23)
- Done since: the pins lock in the runner; fx.js reads `cfg.peal`.
- **test_hollow_safety.py** ("nothing undeclared, unoffered, ill-argued or out of phase reaches it"): opening a panel writes `st.clue`, and the suite compares `st` before and after. Fix: compare without `clue`, or open the panel once before the first copy.
- **fx.js `hollow_peal`**: all strokes are queued when the peal starts, so after a wedge the ones still queued sound on while the arm is shut. Fix: stop them when the nearest carillon's `st.wedge` is set or `st.still` is 1.
- **Hush after release (WP-28 / whoever owns `med.hush`)**: this kind fades only the calls it taught (`med.calls`). selection.md says that hush fades as well.
- **panel.py `CHIPS_MAX` = 12**: a `pick` with more choices silently refuses the rest, also when each has its own button. Any kind with such a verb is hit; `ArgSpec.num` is the way round it.
- **test_hollow_controls_fuzz.py**: S4 calls `economy._fail`, which does not exist; I-CARE counts a fixture without care verbs as a failure.
- **hollow_devices_gallery.mjs**: panel_carillon_seq.png shows the 'Still ringing' strip blank though the server sends its values.

**NEW, Dec 23 11:45 UTC, binding: read the second part of `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/from_coordinator.md`** (LESSONS 110-138; the machine must visibly make and move its product; `out`/`in`; merge factory-next edca05b).

**NEW, Dec 23 12:03 UTC, binding: read the last part of `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/from_coordinator.md`** (merge factory-next ecde7dd before the last gate; blocks under the models are no longer drawn).

## Added by repair 2 (Dec 23)
- **devices.py `state()` / LESSONS 106, 128**: `ensure_clues` is called only when `st.clue is None`. A row whose `st` starts `clue` at 0 (this one) never gets its clue there, so `work` must still call it. Fix: `not isinstance(st.get("clue"), dict)`. Then the call in dev_carillon.work can go.
- **test_hollow_safety.py**: the red line for `carillon` is traced: `st.clue` is the only key that differs, no act reached the kind.
- **Signs (panel_math GLYPHS)**: top stroke 3 (two short marks) over middle stroke 3 (the ring) reads as a face on a rounded bone. Any kind with random signs may show it; this kind leaves out top 3 and bottom 3.
