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

8. The devkit client check of 11:09 (`demo/client/run.py`, PROF) samples the heap straight after it swaps in `demo.st2`, while V8 is still re-optimising `frame()`: 4,030 bytes a frame here, 2,640 for the handbook's own
   `kind_demo.js` (which so fails its own check). With 1,200 frames between the swap and the sampling: 16 and 0.0. Proposed fix: that settling loop before `const ses = new INSP.Session()`.

## Faults in others' files (none changed by this package)
9. `tests/test_hollow_kind.py`, U-E: reads `makes` as per place and at full rate. For a kind that works only in pairs `makes` is per BEAM (economy_minds.md 5: "8 units a beam (both ends)") times bond and tone. Water: 8 x 0.7
   (no bond in the runner's scene) x 1.0 = 5.6; the runner's 5.187 over 38 h is 5.6 less the 7.6 % of the time the beam stands level while a worn woman waits to be replaced (measured, out/d2-yoke/u.py). 2 failures
   (water, heat). Fix: let a kind's check file state what an hour makes in the runner's scene.
10. Same runner, U6: "`miscount` changes nothing but its record". Its effect `stale:ledger` ages the ledger entries of the women in the machine, and the stand-in hive has no ledger entries. With entries it works:
    tests/kinds/yoke.py, "what the hive has on file of the two is out of date". Fix: the stand-in hive gives a held woman a ledger entry.
11. `tests/test_hollow_chores.py`, "the hub's fallback (no row ...)": asks that no job at any drawn kind is a named point, so any live kind with a `KIND.service` row is red (6 named here: restart, unjam). Proved: green
    without the row. Fix: leave the kind's own rows out of `ALL_J`.
12. Devkit `demo/client/check.mjs`, "without power it is at rest": ignores `needs_power=False`. The Yoke draws no power by design (two women lift it), so the beam moves in a dark hall as the server's strokes say.
    Fix: ask this only of kinds that need power. If the coordinator wants the beam to stop in the dark, that is a change of the design's row, not of the drawing.
13. `devices.js` `_power`: a body's own glow (`u.uGlowI`) follows the power but not `st.on`, so a switched-off machine keeps it. A kind cannot override it without breaking the light rule (tried: a step of 0.333).
14. `tests/test_hollow_captive_mind.py --no-world`: its lone woman cannot reach a pair kind's modes (yoke carry, rest, defy, answer). U-M of the runner reaches all seven. Green on factory-next, where no such kind is live.
15. `tests/test_hollow_minds2.py`: "no factory kind is live yet" is red for any live factory kind. Green on factory-next.
16. `tests/test_hollow_cantor2.py --kind yoke`: "defy_with: no rest kind is gentler than yoke" once the row is live. Read as wave order (no gentler rest kind is live yet); NOT proved. Re-run when somnarium is live.
17. `tests/test_hollow_controls_fuzz.py`: S4 `economy._fail` does not exist (the same on factory-next); with `--kinds <one>` also F-8, whose dials belong to kinds that are not in such a run.
18. `tests/test_hollow_ground.py`: "no deck's bank ever falls under 0.6" for the medium harvest and archive hives (0.12, 0.27): the same two failures and numbers on factory-next 46b0af4.
19. The gallery's "together" sheet shows bare floor for this kind: its camera misses a machine 12 m long.
20. The panel sheets show "72 bpm, STEADY" beside "Failing: blood loss" in the failing scene; I did not look into which side is wrong.

## Added by the repair round (some items above are outdated: 8, 9 and 10 are answered by newer kits, 14 and 15 are green now, 16 is proved to be wave order)
21. `tests/test_hollow_kind.py`, U-E: `ue()` waits for `v*units` in `rates()`, but its own whole-machine rule compares with `v`; it so never stops at the first hour and reports the 38 h mean (7.284). Fix: wait for the same number it compares with. With it U-E is green (8.000, 0.08).
22. The runner's `REACH["woman"]` breaks G4 (KeyError 'sex'), because `Bed.woman` sets `over` twice; `REACH["bed"]` is the way round it.
23. `tests/test_hollow_safety.py`, "nothing undeclared ... reaches it": compares `dev.st` whole, but the panel engine itself writes `st.clue` when a panel with a clue lock is opened. Red for any live kind with such a lock. Fix: leave `clue` out of the comparison.
24. Same suite, "each refusal is counted": `devices.REFUSED` holds 500 distinct words; the live kind's junk verbs fill it before the dynamo's turn. Fix: clear it before that section.
25. `kindspec._event` imports `life.mind` for any live row with events, so registry and cantor2 are red on "a clean interpreter loads nothing of the game".

## Added by repair round 2
26. `web/js/person.js`, `Skirt.update` (every kind whose pose bends her knees while she stands, and walkers): the front ring at the knee is pushed out by `thigh * sin(fwd) + legHalf * cos(fwd) + 0.2`, which leaves out the knee's own
    lower front corner. Seen at the Yoke, 1.67 and 1.92 m, beam end down: a strip of bare knee through narrow robes (robe, yukata, kimono, elder robes: up to 1 cm of leg before the cloth) and tall boots through any long skirt (up to 3 cm).
    Reproduce: `out/d2-yoke/r2/legs/legs.py <tree> 0 0 all` (cm of leg before the cloth, skin/over-layer; above 0 shows); pictures `out/d2-yoke/r2/c10_new` (now) and `c10_fix` (with the fix).
    Fix, one line, tried in a scratch copy: `legHalf * (Math.cos(fwd) + Math.sin(fwd))` in place of `legHalf * Math.cos(fwd)`. Then no garment of the 55 shows anything, even at the deeper stroke of 0.107.
    When it is in, the Yoke may bend deeper again (pose_yoke.js DROP and LOW, kind_yoke.js THETA in step).
27. `tests/test_hollow_factory_client.py --kind <key>`: NameError, `ONLY` (line 1439) is a name of the JavaScript part, not of the Python one. The same on factory-next. Without `--kind` the suite passes.
28. `tests/test_hollow_ground.py`, the days without anybody near: red on factory-next (6 lines) and with the Yoke live (5 lines), but not the same lines. With the Yoke live the small labor hive passes, the medium harvest hive's lowest bank is 0.44
    (above 0.6 without it) and the archive hive's 0.26 (0.50 without). With `live=False` in the same tree the result is factory-next's to the digit. The Yoke draws no power but takes two women; why the bank falls was NOT traced. For the balance package or the wave's closer.
29. `tests/test_hollow_cantor2.py`, A12 "a decision at 60 candidates x 47 kinds" (bound 3.0 ms): 3.04 and 3.21 ms here, 3.29 ms on factory-next d219a82a; passed once here in the timed lane. On the edge, not this kind's.
Answered by the newest factory-next (d219a82a): 9, 12, 17, 21, 23, 24, 25 (runner, fuzz, safety, registry and the client check are green now).
