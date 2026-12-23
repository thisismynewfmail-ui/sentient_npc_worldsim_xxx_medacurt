# kitc: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **build** (state of 2026-12-23T12:35Z).
- Branch fp/kitc: 198c9087 A pose that keeps her face shut keeps it in the live figure too; a stand-in walks at her machine's pace. Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/kitc/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/kitc/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- UNFINISHED EDITS are still in its worktree /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kitc (19 files: entient/hollow/devices.py, sentient/world/chunk.py, tests/test_hollow_decks.py, tests/test_hollow_framework2.py, tests/test_hollow_standins.py, tests/test_hollow_ufo_client.py, tools/hollow_devices_gallery.mjs, tools/hollow_people_gallery.mjs): `git -C /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kitc diff`. Read every hunk before you commit: one of them may be a trial change it made to prove a test.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/kitc/verify*/ and may be used, its judgement may not.

