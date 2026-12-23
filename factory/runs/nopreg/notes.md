# NOPREG - working notes (the Hollow never takes a pregnant woman)

Branch fp/nopreg, worktree .claude/worktrees/fp-nopreg, base factory-next f43b66c.

## Checklist
- [x] hollow.takeable(n_or_rec) in sentient/hollow/__init__.py - COMMITTED as 75600db on fp/nopreg (WP-23: merge or copy it verbatim)
- [ ] ufo.py: the ships' picks and the beam
- [ ] cantor.py: the pick (_pick_victim) only
- [ ] manager.py: abduct / abduct_record (is that "restore only"? decide), the restore path's let-go
- [ ] devices.py: put / put_record of someone not yet the hive's
- [ ] background.py: picks and moves out of the world
- [ ] the Maw's intake (dev_maw.py: not my file - through devices.put?)
- [ ] runs/nopreg/for_wp23.md: every call site in alien_mind.py, alien_actions.py, holds.py with the exact line
- [ ] tests/test_hollow_nopreg.py: every taking path, a control, a mutation per refusal; the alien files' paths SKIP
- [ ] words and pictures scan
- [ ] test_hollow.py, _ufo, _saves, _safety, _creative green
- [ ] report.md, doc_delta.md, builder_report.json, owncheck

## For WP-23 (the function is in, 75600db)
- takeable(n_or_rec): an NPC, an index entry or a record; junk is refused.
- takeable_id(npcs, nid): by id. Use it wherever someone may be out of the world: it reads the index AND her record.

## Found: the index's preg can be empty while she is pregnant
NPCManager.sync_record (every 30 s, first in save() and release()) rebuilds the index entry from n.d["body"], which only a
full to_json refreshes. After conceiving in the world the entry's preg is dropped at the next sync, and release() writes her
record with body.pregnant set but the entry empty. Shown by out/nopreg/probes/probe_index_preg.py (log 090011). So a check of
the index alone would let the raids and the ships take her: the picks out of the world must read her record too.
sentient/sim/npcs.py is not this package's: reported, not fixed.
