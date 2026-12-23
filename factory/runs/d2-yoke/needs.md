# d2-yoke needs

## For everyone
1. A lock with `on="slot"` turns I-GUARD red on an empty place: `panel.lock_state` still answers `st: "shut"` there while `_offers_of` (why_not "Nobody is held there.") offers nothing, so
   `test_hollow_panel._want` and the browser check disagree with the offers. The devkit's own demo fails the same two checks (`gate.py --kind demo --only offers,browser`).
   Work-round: give the lock (and its verb) to the device. Proposed fix: `lock_state` answers `"out"` with until 0 (or a new `"none"`) when lk.on == "slot" and the place is empty.
2. The devkit gate's `sec_verbs` says "never offered" of a release verb behind a sequence (`free` after `level`) when an earlier world has already done `level`: its third world drives only what is left. I-OUT and the prefix
   section prove the same verb. Proposed fix: `drive(W, want | step verbs before it)`.
3. A kind's own mode must not be called `talk` (or `limp`): those names are the framework's (talking with the player). `captive_mind._pick_mode` sets `rt["re"] = 0` every tick while the mode is `talk` and nobody
   is engaged, so such a mode never lasts a second. `mind.modes` of the design lists it for the Yoke; it is `answer` here (hold.m `talk`). Proposed: `kindspec` refuses `talk` and `limp` in `mind.modes`.
4. The bodies' heap gate: in `frame()` a `let` number that is merged from several branches inside a loop, `Math.hypot` and `Euler.set` box their values; a `Float64Array` on `v` (as poses do) and prepared quaternions do not.
5. A body that glows by itself needs `ownGlow: true`, or the manager steps `glowK` a second time and the light rule fails (seen here as a step of 0.400).
6. A `sweep` profile is [height, across], not [x, y]: a flat section comes out on its side otherwise.
7. A long low machine may stand over the hall's `hollow_socket` stools: no gallery shows them, so check the block list of the hall.

## Faults in others' files (none changed by this package)
8. `tests/test_hollow_kind.py` (fp/wp31r), U5: counts `hollow_where`, a field of the captive's `n.d`, as an effect name. 2 failures. Fix: read effect names only from the fx calls.
9. Same runner, U6: `tests/kinds/__init__.py` `Panel.answer` answers a pins lock with the original rows, which `panel_math.pins_ok` always refuses, so `miscount` looks refused. Fix: answer with the solved rows.
   tests/kinds/yoke.py opens the lock with solved pins.
10. Same runner, U6: `st.clue` is reported as new because the state is taken before a panel is opened (scratch d3.py: absent before, present after opening). 2 failures. Fix: open the panel, then take the first state.
11. Same runner, G4: "a pregnant woman is refused by put / put_record" gets None. `put` also lets the v1 `frame` and `loom` through, so it is not this kind's. Fix: whoever owns `devices.put` / `target_ok` decides whether
    put refuses or the check asks `target_ok`. NOT settled here: please look at it, it is a floor rule.
12. `tests/test_hollow_captive_mind.py --no-world`: its lone woman and stand-in Devices (no `get`) cannot reach a pair kind's modes (yoke carry, rest, defy, answer). U-M of the runner reaches all seven.
13. `tests/test_hollow_minds2.py`: "no factory kind is live yet" is red for any live factory kind.
14. `tests/test_hollow_factory_client.py` N-5b has 40 cases written in; 44 with this kind live. Its `arbour` pose failure is there on factory-next too.
15. `tests/test_hollow_people.py`: the module copy lacks what poses_all imports (pose_carousel.js first). Same 2 failures on factory-next.
16. `tests/test_hollow_controls_fuzz.py --kinds <one>`: F-8's dials and S4's `economy._fail`. Same 2 failures on factory-next.
17. `tests/test_hollow_cantor2.py --kind yoke`: "defy_with: no rest kind is gentler than yoke" once the row is live. Read as wave order (no gentler rest kind is live yet); NOT proved by a run, because stub rows cannot be set live.
    Re-run when somnarium is live.
18. `tests/test_hollow_registry.py`: 6 failures (14-row counts, CROWNED, R-10), the same on factory-next.
