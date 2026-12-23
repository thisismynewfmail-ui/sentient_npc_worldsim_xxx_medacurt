# Resume note: d5-ganglion (Dec 23, 11:35 UTC, helper machine 7)
The builder on this machine hung at 10:17 UTC in a tool call that never returned; it was stopped. This replaces the older note of 09:37 (which said nothing was committed).
- Committed on fp/d5-ganglion: 62a1d2cf (row, device, words, checks), f9f5c3fb (the model and how she sits in it). All seven files exist.
- Uncommitted in the worktree, and yours to review and commit first: dev_ganglion.py (a BROKEN knot lets the filaments lift without a shunt, so she can get out) and klines/ganglion.py (one thought reworded).
- Never applied: lost_step.txt in this folder, the edit that adds the check `_broken` to tests/kinds/ganglion.py. Read it, then redo it.
- runs/.../draft/ equals the worktree (the docs page is only in the worktree). Work in the worktree from now on. Scratch: /tmp/claude-0/s/066931837401/scratchpad/d5-ganglion/ only.
- Its last three gate runs (101555_*) ended rc=2 in 0 s: they did not run at all. No valid full pass of the gates is known: run them all.
- The branch is behind factory-next: merge it (signed) before anything else, then follow from_coordinator.md in this folder (the per-kind runner, LESSONS 60-105, the mind gate, the machine without power). notes.md's boxes were not kept up to date.
- Still to do: the runner and all acceptance gates, the pictures in every state, live=True, report.md, doc_delta.md, builder_report.json.
