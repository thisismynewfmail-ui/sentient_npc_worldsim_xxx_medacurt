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


**NEW, Dec 23 10:58 UTC, binding: read `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-drover/from_coordinator.md` before you report** (the per-kind runner is in factory-next; LESSONS 60-105).

**NEW, Dec 23 11:45 UTC, binding: read the second part of `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-drover/from_coordinator.md`** (LESSONS 110-138; the machine must visibly make and move its product; `out`/`in`; merge factory-next edca05b).

**NEW, Dec 23 12:03 UTC, binding: read the last part of `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-drover/from_coordinator.md`** (merge factory-next ecde7dd before the last gate; blocks under the models are no longer drawn).
