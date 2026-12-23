# Needs (d1-stepmill)

## For everyone
1. `panel.offer` / `panel.lock_state`: a lock with `on="slot"` on an EMPTY place still sends `st: "shut"`, but its verb is refused (`why_not` -> empty_place).
   The browser then draws a live lock whose answer is "not offered", and I-GUARD fails. Reproduce: `F/runs/devkit/demo/panel/gate.py --only table,offers,browser` on the
   demo itself (3 of 36 views differ; `('guide', 0, 'not offered')`). Proposed fix: in the lock widget's value, for a per-place lock without an occupant, return None (a dash).
   Until then use a device-wide lock (the Stair does: "The rail").
