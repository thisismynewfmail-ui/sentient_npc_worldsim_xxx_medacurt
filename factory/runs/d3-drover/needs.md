# needs.md - WP-D3.6 drover

## For everyone
- `devices.lower_end` rounds the time to 0.1 s, sometimes UP: a care dial that calls it with the projected finish makes held_s rise by up to 0.05 s and the panel's monitor undoes the act (MONOTONE). Pass
  `math.floor(t * 10) / 10`. Proposed fix in devices.py lower_end: floor instead of round.
- `Kind.vals` runs once a place for the slot map: with six places a rich table goes over the 0.3 ms pass. A dict subclass whose get() works a value out when it is read keeps it cheap (dev_drover.Vals).
- `selection_fields.json` (out/wp31s) is not on the helper machines: gen_stubs.py cannot run there.

- A row whose `verbs`/`effects` leave out the generated ones (`dial`, `override`, `ov_open`, `ov_push`, `retune`, and a loot's `take:`) turns test_hollow_registry's R-12 red once the kind is live: panel.compiled
  writes them into SPECS in place, so dump() in a process that opened a panel differs from the tool's. Name them in the row.

## For the coordinator
- tests/test_hollow_factory_client.py, live `drover` (every kind whose pose lives in its own file): "pose is in HOLD_KINDS" - the harness imports poses.js, not poses_all.js, so no registered pose is known. Fix: import
  poses_all.js in the harness (line ~182).
- demo/look/check_fit.py (devkit) holds her at the static seat while a carried machine turns past her: for every kind with `slotFrame` its hits are false (a leg through a head). Place her by `K.slotFrame` each moment, or run with
  `a: 0, w: 0` (what I did).
- tests/test_hollow_kind.py: `--world` is not there yet; tests/kinds/drover.py has its `world(ctx, w)` ready. G4 is skipped until `hollow.takeable` lands, U-C until chores.py (WP-23).
- LESSON 103's check ("its lights are down"): the drover's `uInner 0.35`, `uI 0.28`, `uI 0.85` that stay on at pw 0 are the daylight in the shaft, its motes and the webs it shines through: the sun, not the hive.
- tests/test_hollow_minds2.py: "no factory kind is live yet" is false as soon as one is; M4 should name the live ones as known.
- tests/test_hollow_cantor2.py A12 (3.2-5.4 ms against 3.0) is red on factory-next itself on this loaded machine; nothing of the drover's.
- tests/test_hollow_controls_fuzz.py --kinds drover: F-8 (its stand-in dials are not in the run) and S4 (`ECO._fail` is gone): the known two (LESSONS 43). Every other section is green.
- The per-kind gate cannot prove a `free` that needs lock and pin first (it skips verbs already seen): proven by I-PREFIX and tests/kinds/drover.py.


## From the repair round (coordinator)
- **The ring must not go live in a hive before the tile's `lk` and `g` reach the browser** (`devices.TILE_V2` False: `g` = {}, the whole ring is drawn round its anchor cell, 6.5 m off the women). kitc's item 5.
- tests/test_hollow_safety.py with the drover live, three reds that are the suite's or the design's: (1) 'lock' is in `devices.HARM_WORDS`, while integration 2.2 orders the RELEASE verb `lock` for this kind: exempt a verb whose class
  is `release`; (2) "nothing undeclared ... changed" compares `st` before and after and the panel engine writes `st.clue` at the first open: leave `clue` out of the comparison; (3) see report.md for the refusal count.
- `put_record` should copy her body's energy into the index as `taken.energy` when she is put in out of the world. The ring reads it if it is there (`Drover.meet`) and otherwise takes the entry gate's least, 0.4: careful, so the far
  round is slower than it need be (three game hours: tone 0.52 far against 0.57 near for energy 0.6).
- tests/kinds: `REACH["woman"]` with a `sex` key makes G4 raise KeyError 'sex' (`woman()` sets **over after REACH's). I use `REACH["bed"]` instead.
- The amber WARN on the place cards of rested women is the framework's load band (`panel_math`: load = min(pace, own) / 1.1 x (1.3 - tone) = 0.41 is "Steady", tone 1, and the browser's word for tone 1 is "warn"). The kind cannot change
  it. Proposal: a band called Steady is tone 0, or tone 1 says "watch".
- `panel.q` costs about 5 us a float (`round_d` checks the type of each three times): with a slot map of six places it is a third of the Held tab's pass. A fast path for a finite float would give every kind room.
- A long skirt has no seated shape: on any bench wider than her the bench's ends cut the cone's sides (here about 150 cm2 a side at 1.50 m; the loom has the same). It belongs in person.js.

## Second half of the repair round (merged with factory-next of 12:43 and after; this replaces what is said above where they differ)
- Settled by the merge: test_hollow_safety, framework2, minds2, controls_fuzz (S4 runs), cantor2, kind --world are green with the drover live.
- **tests/hivetwin.py `compare` (I-CARE)**: a field of MED_DOWN that a captive would have GAINED in the twin (tone, by walking) counts as harm when a player's `ease`, `lock` or `override` stops the round: "care0 end:tone 0.8486 against 0.8", where
  0.8 is what she had before the act. No kind that gives tone or bone can have a stop and pass. Fix: `compare(..., began=start)` with `min(bv, began[nid][f]) - ov > t` for MED_DOWN, `began=start` passed in `twin_check`. Tried on a copy: 10 verbs, nobody
  worse, on 5 seeds of 6; the sixth (FUZZ_SEED 4) names only the dynamo's walker (pain 0.144 against 0.238). She is also named after the drover's `cell` at FUZZ_SEED 3, which touches nobody: a wheel's stumble falling differently in the two twins.
- **tests/test_hollow_factory_client.py line ~1439**: `ONLY` is a name of the page's JS, not of the Python: `--kind <key>` ends in a NameError for any kind. All its checks before that line pass; on a copy with the name repaired: ALL OK.
- **tests/test_hollow_people.py, the fit section**: a kind with `carried: true` moves its women with `slotFrame`, but `run()` holds them at the static seats while the boom turns past them (forearm 8.9 cm at seat 1). `runs/d3-drover/verify/fit_carried.py`
  patches the same harness to place them by `slotFrame`: six seats, 576 moments each, nothing inside anybody; what is left is the seated long skirt of the 1.50 m woman, cut by the kerb's ends.
- **panel.q**: `test_hollow_panel_kind`'s values pass for six places is 0.26-0.29 ms on quiet cores and 0.38-0.49 beside other runs (limit 0.3). A quarter of it is `q` -> `round_d`. A bit-identical fast path (checked on 200 000 floats, all decimals):
  `if type(v) is float and type(dec) is int and 0 <= dec <= 9: t = v * P10[dec] + 0.5; return None if v - v != 0.0 else math.floor(t) / P10[dec] + 0.0` (fall through when t is not finite).
