# ways1: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **build** (state of 2026-12-23T12:38Z).
- Branch fp/ways1: 6e26e0ca Merge factory-next into fp/ways1 (the generator timed against a fixed piece of work, live kinds). Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- UNFINISHED EDITS are still in its worktree /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways1 (2 files: entient/hollow/hive2/ways.py, tests/test_hollow_ways.py): `git -C /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways1 diff`. Read every hunk before you commit: one of them may be a trial change it made to prove a test.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/ways1/verify*/ and may be used, its judgement may not.

