# NOPREG - what this package needs from files that are not its own

Nobody pregnant gets past any of these today (every caller asks `hollow.takeable` first); 1 and 2 are the second lock on the
door and one thing the player can see.

## 1. sentient/hollow/manager.py (WP-30; "restore only" for this package)

Import `takeable, takeable_id` from `.` and:

- `take`, line 1221: `if hive is None or not target_ok(n.sex, n.age, n.alive):` -> `if hive is None or not takeable(n):`
- `abduct_record`, line 1261: `not target_ok(sm.get("sex"), sm.get("age"))` -> `not (takeable(sm) and takeable(rec))`
- `ufo_check` (F6), after line 2505 (the `target_ok` refusal):

      if not takeable_id(mgr, nid):
          return {"ok": False, "why": "They won't take her.", "hive": None}

  **Shows today.** The ship itself refuses her, so F6 at a pregnant woman reads "The hive's ship is not ready." And with no
  hive within 1600 blocks one is founded near her town first, for nothing.

tests/test_hollow_nopreg.py drives the first two already and turns from SKIP to a check by itself once manager.py imports
`takeable`.

## 2. sentient/sim/npcs.py (base game)

`sync_record` rebuilds the index entry from `n.d["body"]`, which only a full `to_json` refreshes. So the entry's `preg` of a
woman who conceived in the world is dropped at the next sync (30 s) and stays empty when she goes out of the world, although her
record is right. And a birth out of the world clears the entry but not the record's `body.pregnant`. Whoever reads only
`index[nid]["preg"]` (the base game's own out-of-world births do) can miss her. Proof: out/nopreg/probes/probe_index_preg.py,
log 090011. The Hollow's picks read both, so they fail closed.

## 3. CLOSED (green in the preview at 90af7d5, log 130118). tests/test_hollow_safety.py on the preview since the registry stubs (WP-31s; the coordinator gave the file to `kitd` too)

Red on factory-next itself (4bf2378, unchanged tree, `--unit`: log 103636, the first two), green on this package's code
without the stubs (d05cc58, `--unit`: log 103652). Three failures, one cause: the suite walks every registered holding kind, and
30 of the 40 are stubs that no hive builds (probe: log 104050).

- `sec_verbs`, lines 612 and 620 (the v2 table's check, 635): a stub declares no verbs (`{}`), the check wants `{"free": "release"}`;
- `floor_fuzz`, line 1401: `kinds = [kd for kd in sorted(D.KINDS) if D.KINDS[kd].holds]`, then `_free_device` calls `min()` on
  an empty list and the whole vital floor section is lost.

**In hand:** WP-31s has given `kitd` its own patch for the same places (runs/kitd/from_wp31s.md, runs/wp31s/safety_live.patch).
The whole suite on this branch, its lists held to the live kinds in memory (out/nopreg/probes/safety_live.py): report.md,
section 5.

## 4. sentient/hollow/dev_berth.py, docstring line 6 (WP-21b)

"a pregnancy waits": the one mention left in the Hollow's code (already [pending] in tests/data/words_allow.txt). Suggested:
"no base-game timer runs".

## 5. sentient/hollow/cantor.py `_cand`, line 1003 (KITS / KITD; "the pick only" for this package)

KITD's new question in alloc.py:1271 reads `c["preg"]`, but the snapshot never puts it there: for a woman out of the world the
allocator still plans a place, and the door refuses it (nobody is put anywhere; a plan is spent). One key more in `_cand` closes
it: `"preg": sm.get("preg")`. (In the world it works: the snapshot carries her `body`.)
