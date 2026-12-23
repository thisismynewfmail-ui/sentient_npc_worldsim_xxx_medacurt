# d2-yoke needs

## For everyone
1. A lock with `on="slot"` turns I-GUARD red on an empty place: `panel.lock_state` still answers `st: "shut"` there while `_offers_of` (why_not "Nobody is held there.") offers nothing, so
   `test_hollow_panel._want` and the browser check disagree with the offers. The devkit's own demo fails the same two checks (`gate.py --kind demo --only offers,browser`).
   Work-round: give the lock (and its verb) to the device. Proposed fix: `lock_state` answers `"out"` with until 0 (or a new `"none"`) when lk.on == "slot" and the place is empty.
2. The devkit gate's `sec_verbs` says "never offered" of a release verb behind a sequence (`free` after `level`) when an earlier world has already done `level`: its third world drives only what is left. I-OUT and the prefix
   section prove the same verb. Proposed fix: `drive(W, want | step verbs before it)`.
