# wp30: you go on where another agent was stopped

**Binding, read first:** runs/wp30/from_coordinator_dec23.md (what the coordinator's trial of 6108e34a showed: the red suites and the empty looms to cure at the root), then last_steps.md, notes.md, from_integ.md.

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **build** (state of 2026-12-23T12:35Z).
- Branch fp/wp30: 6108e34a Merge factory-next at 03c9c9d into fp/wp30 (the kits' second round, `takeable` everywhere, the Tally Spindle). Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp30/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp30/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- It left no uncommitted edits.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/wp30/verify*/ and may be used, its judgement may not.

