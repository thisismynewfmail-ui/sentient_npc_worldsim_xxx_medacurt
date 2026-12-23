# wp21a: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **repair 1** (state of 2026-12-23T12:35Z).
- Branch fp/wp21a: 80229a9f Hollow devices: release_record's docstring in the words factory-next has, so the merge is clean (WP-21a repair). Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp21a/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp21a/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- It left no uncommitted edits.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/wp21a/verify*/ and may be used, its judgement may not.

An older resume note: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp21a/resume_note_before.md.
