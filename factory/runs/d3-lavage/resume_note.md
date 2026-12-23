# d3-lavage: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **repair 2** (state of 2026-12-23T12:37Z).
- Branch fp/d3-lavage: e4951a83 Merge factory-next (ecde7dd) into fp/d3-lavage. Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-lavage/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-lavage/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- UNFINISHED EDITS are still in its worktree /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-lavage (3 files: entient/hollow/dev_lavage.py, sentient/hollow/kspec/lavage.py, web/js/hollow/kind_lavage.js): `git -C /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-lavage diff`. Read every hunk before you commit: one of them may be a trial change it made to prove a test.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/d3-lavage/verify*/ and may be used, its judgement may not.

An older resume note: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-lavage/resume_note_before.md.
