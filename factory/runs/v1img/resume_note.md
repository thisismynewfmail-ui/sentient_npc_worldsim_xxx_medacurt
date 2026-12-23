# v1img: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **repair 1** (state of 2026-12-23T12:35Z).
- Branch fp/v1img: a864beaa Cocoon: the bands go with her as what she feels changes. Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1img/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1img/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- UNFINISHED EDITS were saved as /tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1img/uncommitted.patch (made on a864beaa0): read it, then `git -C /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-v1img apply --3way /tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1img/uncommitted.patch` and keep what is right. One hunk may be a trial change it made to prove a test.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/v1img/verify*/ and may be used, its judgement may not.

An older resume note: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1img/resume_note_before.md.
