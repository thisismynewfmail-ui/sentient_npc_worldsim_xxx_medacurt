# d1-galvanic builder notes (Galvanic String)

State: EARLY_START (stubs not landed yet): reading, design, draft under draft/.

## Checklist
- [ ] read: devices.py, kindspec.py, panel.py + wp21b tables, dynamo/loom, minds, lines, client library, tests
- [ ] design.md
- [ ] drafts of the seven files (draft/)
- [ ] stubs landed -> ff-only factory-next, lay drafts over
- [ ] kspec row + st keys (R-1..R-12)
- [ ] procedure + bg + eco hooks
- [ ] panel (controls, invariants, fuzz)
- [ ] mind + lines
- [ ] tests/kinds/galvanic.py
- [ ] model
- [ ] pose
- [ ] pictures read, review.md
- [ ] docs page
- [ ] live=True, acceptance suites through hrun
- [ ] owncheck, merge factory-next if moved
- [ ] report.md, doc_delta.md, needs.md, builder_report.json

## Slip, put right
- 09:42 UTC: I made a detached scratch worktree `.claude/worktrees/galv-scratch` in the repository (factory-next + wp31r merged locally), outside my own worktree. Checked it was mine, clean and on no branch; exported it to `runs/d1-galvanic/tree` and removed it 09:44 UTC. One unreferenced merge commit (e7fb3d2) stays in the object store until git's own gc. No branch, other worktree or remote was touched.
