# WP-D3.4 carillon: working notes and checklist
Base: factory-next f43b66c. Worktree: .claude/worktrees/fp-d3-carillon, branch fp/d3-carillon. No commit before the stubs land.

## Checklist
- [x] coordinator_notes.md, EARLY_START.md, allow.txt
- [x] plan 0-1, 2.0, WP-D3.4, 4, 5, 9, App. A/B/C; decisions.md; integration rows; ECONOMY 5-7; CONTROLS 4.1.5; CLIENT 6.0/6.5; LAYOUT 4.8/8
- [x] kindspec.py, klines loader, dev_fixtures, devices.py (Kind base)
- [x] panel.py (Controls), ambient.py, economy.py (sabotage/lockout), cantor call paths
- [x] client contract (kinds_common, devices.js, biomech, bmat, fx, audio)
- [x] galleries and tests' expectations of a fixture
- [x] design.md
- [x] drafts: kspec, dev, klines, tests, kind js, pose js, docs
- [x] stubs in factory-next -> ff-merge -> lay drafts over -> commits
- [x] own checks green
- [x] model rendered, read, iterated
- [x] live=True
- [x] gates (registry, kind, kind --world, panel, controls fuzz, floor2, minds2, lines, captive_mind, cantor2, castes2, factory client, people, devices, shaders, words)
- [x] galleries read, review.md
- [x] owncheck, needs.md, report.md, doc_delta.md, builder_report.json

Closed at 593e81e. Not run: kind --world (no such option), floor2 (absent), panel --world. See report.md.


**NEW, Dec 23 10:58 UTC, binding: read `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/from_coordinator.md` before you report** (the per-kind runner is in factory-next; LESSONS 60-105).

## Repair, closed at 3bbad8ed
- [x] 19 findings confirmed, 18 fixed, S5 handed on
- [x] checks and mutations, gates, gallery read, documents
- [ ] kind --world: no such option

**NEW, Dec 23 11:45 UTC, binding: read the second part of `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/from_coordinator.md`** (LESSONS 110-138; the machine must visibly make and move its product; `out`/`in`; merge factory-next edca05b).

**NEW, Dec 23 12:03 UTC, binding: read the last part of `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/from_coordinator.md`** (merge factory-next ecde7dd before the last gate; blocks under the models are no longer drawn).

## Repair 2, closed
- [x] five findings confirmed and fixed; checks, mutations, gates, gallery, documents
