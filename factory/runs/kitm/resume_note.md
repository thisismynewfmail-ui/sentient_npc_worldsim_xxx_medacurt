# kitm: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **build** (state of 2026-12-23T12:38Z).
- Branch fp/kitm: adf0952d test_hollow_creative.py: the panel is worked as a player works it, whichever machine it is. Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/kitm/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/kitm/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- It left no uncommitted edits.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/kitm/verify*/ and may be used, its judgement may not.


Correction (farm 6): there ARE uncommitted edits, in the trial tree .claude/worktrees/live (not in fp-kitm): tests/test_hollow_creative.py differs from fp/kitm and tools/zz_kitm_tour.mjs exists only there; the tree still stands as it was, copies in live_uncommitted.patch here. The heavy gate the stopped agent had started (gate.sh heavy) was stopped too: its results are incomplete, run it again. adf0952d is merged into the preview by the coordinator.
