# NOPREG - working notes (the Hollow never takes a pregnant woman)

Branch fp/nopreg, worktree .claude/worktrees/fp-nopreg, base factory-next f43b66c, merged up to 90af7d5 (6aea4703).

## Checklist
- [x] hollow.takeable(n_or_rec) in sentient/hollow/__init__.py - COMMITTED FIRST as 75600db (WP-23 copied it verbatim)
- [x] ufo.py: the ships' picks, the way, the hover, the beam, the roll, the fetch (12fa22e)
- [x] cantor.py: the pick (_pick_victim) only (12fa22e)
- [x] devices.py: put / put_record of someone no device holds yet, the player's canister (12fa22e); the Maw's intake goes
      through put (dev_maw.py is not this package's)
- [x] manager.py: the restore's let-go only (d05cc58). take / abduct_record / ufo_check are outside "restore only": the exact
      lines are in report.md for whoever owns them
- [x] background.py: read, nothing to change (it has no pick of anyone from outside)
- [x] runs/nopreg/for_wp23.md: every call site in alien_mind.py, alien_actions.py, holds.py - all in WP-23's branch, which has this one merged (031c1aa)
- [x] tests/test_hollow_nopreg.py: every taking path, a control, a mutation per refusal; the alien files' paths SKIP until
      WP-23's merge, and pass as checks on a scratch merge with it (fp/wp23 f63debe)
- [x] tests/test_hollow_saves.py: the older save (9f744be)
- [x] words and pictures scan
- [x] report.md, doc_delta.md, owncheck CLEAN
- [x] test_hollow_ufo, _saves, _safety, _creative green; test_hollow.py: 1 intermittent red in 3 runs (report.md 5)
- [x] builder_report.json

## For WP-23
- takeable(n_or_rec): an NPC, an index entry or a record; junk is refused.
- takeable_id(npcs, nid): by id. Use it wherever someone may be out of the world: it reads the index AND her record.

## Found: the index's preg can be empty while she is pregnant
NPCManager.sync_record (every 30 s, first in save() and release()) rebuilds the index entry from n.d["body"], which only a
full to_json refreshes. After conceiving in the world the entry's preg is dropped at the next sync, and release() writes her
record with body.pregnant set but the entry empty. Shown by out/nopreg/probes/probe_index_preg.py (log 090011). So a check of
the index alone would let the raids and the ships take her: the picks out of the world must read her record too.
sentient/sim/npcs.py is not this package's: reported, not fixed.
