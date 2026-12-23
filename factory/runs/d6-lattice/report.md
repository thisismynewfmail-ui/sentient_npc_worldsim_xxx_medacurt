# WP-D6.1 lattice: report of the first builder (main machine), Dec 23, 09:10-09:52 UTC

**Not built. Handed over.** `resume_note.md` (09:43) gives the package to a helper machine and asks for a handover with no commits. Nothing is committed; the worktree is clean at f43b66c; `live` is False in the draft.
The stubs had not landed in factory-next at 09:50.

Run, with results:
- `python3 -B try_draft.py` and `--strict` (a temporary copy with live=True): the row, the lines and the module load through the real loaders and the kind registers. First try failed (WORDS named `watch`, not a mode); fixed.
- `node --check` on kind_lattice.js and pose_lattice.js: syntax only.
- The ring's arithmetic: six seats at r 3.1 all face the centre; 0.64 m (slots 0, 3) and 0.19 m (the rest) from their cells.
- A few of the line rules by a small script (counts, lengths, repeats, some banned words). Not the suite.

Not run: every test suite, the per-kind runner, the panel gate, check_pose, both galleries, owncheck. No picture was rendered or read.

Files: design.md, notes.md (facts, traps, open points), needs.md, try_draft.py, draft/ (state of each file in notes.md).
