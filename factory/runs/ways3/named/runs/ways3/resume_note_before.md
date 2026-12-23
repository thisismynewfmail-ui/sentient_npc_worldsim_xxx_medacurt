# CORRECTION (read first; newer than the text below)
The branch had been set back by a sync; it is restored: fp/ways3 = ed2188f1, all of the builder's eight commits, and the worktree is clean. There are NO unfinished edits: the "8 files" below were just those commits. The
verdict's last finding (branch state) is thereby settled. You are the REPAIRER of the first verdict (11 findings, verdict.json); from_coordinator.md (design v1.1) is binding and was not followed yet.

# ways3: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **repair** (state of 2026-12-23T12:38Z).
- Branch fp/ways3: f801bdb1 The racks run in the browser: rails, trolleys, racks, loads, hatches, the hoist (ways.js) and their gallery. Everything committed there is its work: keep it, do nothing twice.
- No record of its last steps.
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways3/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- UNFINISHED EDITS are still in its worktree /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways3 (8 files: docs/hollow-kinds/ways.md, tests/hollow_ways_client.mjs, tests/test_hollow_ways_client.py, tools/hollow_ways_gallery.mjs, web/js/hollow/fx.js, web/js/hollow/vessels.js, web/js/hollow/ways.js, web/js/hollow/ways_math.js): `git -C /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways3 diff`. Read every hunk before you commit: one of them may be a trial change it made to prove a test.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/ways3/verify*/ and may be used, its judgement may not.

