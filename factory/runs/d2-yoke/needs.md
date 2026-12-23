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
