# kitp: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **repair 1** (state of 2026-12-23T12:37Z).
- Branch fp/kitp: 607ea005 Merge factory-next (ecde7dd3) into fp/kitp: the registry suite with live kinds, rows refused at the door. Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/kitp/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/kitp/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- UNFINISHED EDITS are still in its worktree /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kitp (1 files: entient/hollow/panel.py): `git -C /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kitp diff`. Read every hunk before you commit: one of them may be a trial change it made to prove a test.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/kitp/verify*/ and may be used, its judgement may not.

