# ways2: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **verify** (state of 2026-12-23T12:38Z).
- Branch fp/ways2: 529691dc docs: the living ways, how they work and how a player meets them. Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways2/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways2/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- It left no uncommitted edits.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/ways2/verify*/ and may be used, its judgement may not.


Read also `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways2/from_coordinator.md`, to its end: the coordinator's newest words for this package.
