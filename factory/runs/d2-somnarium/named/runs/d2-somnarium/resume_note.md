# d2-somnarium: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **repair 2** (state of 2026-12-23T12:37Z).
- Branch fp/d2-somnarium: c78fe8cd Somnarium: the panel's words for her modes are back (WP-D2.2). Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-somnarium/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-somnarium/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- UNFINISHED EDITS are still in its worktree /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d2-somnarium (1 files: eb/js/hollow/kind_somnarium.js): `git -C /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d2-somnarium diff`. Read every hunk before you commit: one of them may be a trial change it made to prove a test.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/d2-somnarium/verify*/ and may be used, its judgement may not.

An older resume note: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-somnarium/resume_note_before.md.
