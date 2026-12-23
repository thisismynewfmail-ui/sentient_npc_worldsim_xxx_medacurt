# wp25: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **repair 2** (state of 2026-12-23T12:35Z).
- Branch fp/wp25: ce5b75ec map.js: a stair's label keeps out of the deck's title and moves before it is dropped. Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp25/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp25/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- UNFINISHED EDITS were saved as /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp25/uncommitted.patch (made on ce5b75ec1): read it, then `git -C /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp25 apply --3way /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp25/uncommitted.patch` and keep what is right. One hunk may be a trial change it made to prove a test.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/wp25/verify*/ and may be used, its judgement may not.

