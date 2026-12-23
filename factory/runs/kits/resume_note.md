# kits: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **build** (state of 2026-12-23T13:00Z).
- Branch fp/kits: c922a40e KITS: a launch and a black start ask the spire first (9, LL). Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/kits/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/kits/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- UNFINISHED EDITS are still in its worktree /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kits (61 files: docs/hollow-kinds/carillon.md, docs/hollow-kinds/tally.md, sentient/ai/society.py, sentient/hollow/background.py, sentient/hollow/beat2.py, sentient/hollow/cantor.py, sentient/hollow/dev_carillon.py, sentient/hollow/dev_tally.py): `git -C /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kits diff`. Read every hunk before you commit: one of them may be a trial change it made to prove a test.
- Notes for this package from others and from the coordinator: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/kits/needs_routed.md, from_*.md, coordinator_look.md, and on a helper machine the newer copies in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/kits/from_main/. Read them now and again before your report.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/kits/verify*/ and may be used, its judgement may not.

