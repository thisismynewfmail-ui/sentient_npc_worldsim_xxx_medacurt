# d1-throatway: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **verify** (state of 2026-12-23T12:38Z).
- Branch fp/d1-throatway: f350f157 WP-D1.6 throatway: the far station's tile says that she is on her way. Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-throatway/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-throatway/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- It left no uncommitted edits.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/d1-throatway/verify*/ and may be used, its judgement may not.

An older resume note: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-throatway/resume_note_before.md.
