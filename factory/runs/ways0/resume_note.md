# ways0: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **build** (state of 2026-12-23T13:00Z).
- Branch fp/ways0: 460a9451 Merge factory-next (at 90af7d5a) into fp/ways0. Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways0/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways0/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- It left no uncommitted edits.
- Notes for this package from others and from the coordinator: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways0/needs_routed.md, from_*.md, coordinator_look.md, and on a helper machine the newer copies in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways0/from_main/. Read them now and again before your report.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/ways0/verify*/ and may be used, its judgement may not.

