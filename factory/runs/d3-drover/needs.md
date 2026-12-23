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
- same suite, N-5b "drover moved 6.970 m": `server_geometry` makes its dev without `hub` (and `path`), so `ax` is the centroid of the places; Devices.geometry gives the hub's own cell for a kind that has one. The drover's hub
  is 7 m up. Fix: give the stand-in dev the layout's `hub` for the kinds that have one, or skip them.
- tests/test_hollow_kind.py (fp/wp31r d01ac2e): (a) U4 `phrase`: the player's words travel in ah["phrase_ev"], which captive_mind._tick reads after SpyMind has listened (also reported by d5-consoler); proven in tests/kinds/drover.py;
  (b) U6 "st.clue (new)": the state is taken before the first panel message, which writes the clue of every kind with a timing or align lock; call panel.ensure_clues before the snapshot; (c) G4 `put` / `put_record` of a woman who
  may not be taken returns None: red for `cocoon` too; (d) `--world` is not there yet: tests/kinds/drover.py has its `world(ctx, w)` ready.
- tests/test_hollow_minds2.py: "no factory kind is live yet" is false as soon as one is; M4 should name the live ones as known.
- tests/test_hollow_cantor2.py A12 (3.2-5.4 ms against 3.0) is red on factory-next itself on this loaded machine; nothing of the drover's.
- tests/test_hollow_controls_fuzz.py --kinds drover: F-8 (its stand-in dials are not in the run) and S4 (`ECO._fail` is gone): the known two (LESSONS 43). Every other section is green.
- panel gate, "browser": `[(<align lock's verb>, 0, 'not offered')]` for every kind with an on-slot align lock, the handbook's demo too: the browser draws the lock usable at an EMPTY place while the server refuses it.
- integration's entry rule `body.energy >= 0.4` is a body.* clause: always False out of the world, so a far hive's Cantor never chooses the Ring for anyone (first builder's finding).
- The per-kind gate cannot prove a `free` that needs lock and pin first (it skips verbs already seen): proven by I-PREFIX and tests/kinds/drover.py.


**NEW, Dec 23 10:58 UTC, binding: read `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-drover/from_coordinator.md` before you report** (the per-kind runner is in factory-next; LESSONS 60-105).
