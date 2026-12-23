# NOPREG - the Hollow never takes a pregnant woman (fp/nopreg)

Brief: runs/nopreg/coordinator_notes.md (no plan section) and decisions.md, "No pregnancy and no birth anywhere in the
Hollow". Base factory-next f43b66c, merged up to 90af7d5 (6aea4703: the tree is then byte for byte the preview's). Line numbers below are those of the branch's head.

## What it does now

- **`hollow.takeable(n_or_rec)`** (sentient/hollow/__init__.py:84): `target_ok` and not pregnant, for a person in the world, an
  index entry or a record. Whatever cannot be read is refused.
- **`hollow.takeable_id(npcs, nid)`** (:104): the same by id. In the world it asks her body; out of it the index entry AND
  her written record, because the entry can be behind the record (see "Found").
- Every place in ufo.py, cantor.py and devices.py that chooses or takes someone asks it (table 1).
- **An older save's pregnant captive is let go by the load** (manager.py `_heal_let_go`, `_let_go_at_load`, `_resumed`):
  - out of her device by its own release, reason "bound": quiet, what the device holds of her given back, no scar - also where
    only the device still has her and her own record says nothing of it (a save cut short);
  - off a stand, a crown, a cord; out of a ship's rack or a pen; off the hive's orders and moves;
  - set down before the hive's gate at the land's height, free (`escaped`, "let go"); the hive's alarm stays as saved;
  - her pregnancy goes on from where it stood, put forward by the time she was held, once.
- The alien files are WP-23's. It has every line of runs/nopreg/for_wp23.md in its branch (fp/wp23, 031c1aa: this
  branch at ebbcdeb is merged there).

## 1. Call sites changed

| file:line | the moment |
|---|---|
| ufo.py:344 `_eligible` | a ship's launch, F6's included, and the raid's pick out of the world (index and record) |
| ufo.py:362 `_still_ok` | asked again at every step of the way |
| ufo.py:680 `_st_hover` | the last look, over her head |
| ufo.py:879 `_beam_start` | the beam: the taking in the world |
| ufo.py:999 `_roll` | the beam out of the world (index and record) |
| ufo.py:1100 `_pick_live` | a raid's pick in the world |
| ufo.py:1189 `_fetch` | the crew sent in, when the world is no longer round her (index and record) |
| cantor.py:649, :666 `_pick_victim` | the raids and lures out of the world, v1 and v2: the pool asks the entry; the one drawn asks her record too, else another is drawn |
| devices.py:2329 `_place_from_capsule` | the player's canister at a device: asked before it is opened, so she stays in it ("It won't take her.") |
| devices.py:2362 `put` | a device's put in the world of one no device holds; so also the Sorting Maw's intake (dev_maw.py:97) |
| devices.py:2477 `put_record` | the same out of the world (index and record); so also `intake_record` |

`_pick_victim` with nobody refused uses the same single roll and makes the same choice as before: 200 of 200 in the test.

**KITD's 5b46884, in the preview since 11:00, took this package's text of `takeable` and of the three devices.py lines as it
stood** (its commit says so), so those lines are in the preview by its merge, and the two branches meet without a double. It
added two questions that were not mine to add: background.py:1138 `_refuse` (a move out of the world of one no device holds)
and alloc.py:1271 (the allocator plans nothing for her).

## 2. Call sites left, and why

**Women already the hive's** (the brief: these stay `target_ok`):

- alloc.py 1545, 1994, 2268, 2350, 2410, 2441, 2951, 2979; cantor.py 1301, 1423, 1605, 1714; background.py 1136;
  gallery.py 200, 238; devices.py 2377 (`_refuse`), 2458 and 2997; holds.py 1229 and 1996.
- `put`/`put_record` of one a device already holds: a refusal in mid-move would leave her nowhere.
- ufo.py `_aboard_victim`, `_aboard_record`, `_unload`, `_pending_intake`, `_recover`, `_orphan`: whoever is already taken. A
  save made in mid-beam or on the pad is covered: they go on only with someone the index still calls a captive, which the
  let-go ends (both are in the test, with the ships' own next step run after the load).

**background.py: not changed by this package.** It has no pick of anyone from outside; its moves are of the hive's own.

**Not a taking:**

- dev_memory.py 204: whom a captive loves, kept as material for a Mask's story. Whom a Mask lures is asked in WP-23's files.
- devices.py 2327: the canister's first question, for its own words ("adult women only"); 2329 asks the rest.
- manager.py 1015 `_prefill`: women made on the spot for a new hive, never pregnant; `put_record` asks all the same.
- the Tow Tether in the player's own hand: the base game's collar path.

**Outside what this package may edit** (manager.py is "restore only" here). Nobody gets past these, because every caller asks
first; the lines are for whoever owns them:

- manager.py 1221 `take`: `not target_ok(n.sex, n.age, n.alive)` -> `not takeable(n)`
- manager.py 1261 `abduct_record`: `not target_ok(sm.get("sex"), sm.get("age"))` -> `not (takeable(sm) and takeable(rec))`
- manager.py 2504 `ufo_check` (F6): add after it
  `if not takeable_id(mgr, nid): return {"ok": False, "why": "They won't take her.", "hive": None}`.
  **This one shows today**: F6 at a pregnant woman is refused by the ship itself, so the player reads that no ship is ready -
  and if no hive is within 1600 blocks, one is founded near her town first, for nothing.

The three alien files' lines are in runs/nopreg/for_wp23.md.

## 3. Words and pictures

pregnan, birth, child, offspring, womb, gestat, breed (and foetus, embryo, egg, spawn, hatch, brood, baby, mother, born) over
sentient/hollow and web/js/hollow (klines and captive_lines included), every file type. **Nothing of the Hollow's refers to
pregnancy, birth or offspring.** What the words do find:

- bare code keys (`body["pregnant"]`, `preg`) in __init__.py, devices.py, manager.py;
- the rules that keep children out (gallery, alien_mind, alien_actions, town_watch, hooks);
- the townspeople's own family: captives who think of their mothers, a Mask's lure in the voice of a grown daughter or a
  mother, the memory loom reading whom she loves. These are people's ties, not the Hollow's; I left them;
- `child` in DOM calls, and `B.child = 1` in alien.js:75: the body builder's growth factor, 1 = an adult's proportions.

Pictures: the Hollow's icons (web/js/icons.js), block textures (web/js/textures.js) and sounds (web/js/audio.js) read entry by
entry. The Hush Cradle is drawn as an empty lit shell on a cord, nobody in it; its pose is "curled on her side", which
decisions.md lists as neutral.

Two words left, in files of others: docs/hollow.md:136 says "(fetal)" for that pose (doc_delta.md, entry 3); dev_berth.py's
docstring names the base game's timer (WP-21's, already [pending] in tests/data/words_allow.txt).

## 4. Tests

- **tests/test_hollow_nopreg.py** (new, on stand-ins, no world): every path driven twice, with an adult woman who must be
  taken (else the check proves nothing) and with a pregnant one, by each place the game keeps it, who must be left byte for
  byte as she was. The let-go from each of 14 ways of being held, in a v1 hive and a factory hive, by the index, by the record
  and by both; after each the game's own next steps run (a ship's lift, the wait on the pad, a unit's walk home) and must not
  take her back by a name left somewhere. The alien files' paths are SKIPs until the tree has WP-23's lines, then checks.
- **tests/test_hollow_saves.py**: the fixture's old save, eleven of its women made pregnant in eleven ways of being held, by the
  game's own functions; saved, looked for in the saved files, loaded again. Each is before the gate, on the ground, free, her
  pregnancy put forward by the time she was held; the seven others where they were saved, the alarm as saved, no birth.

## 5. Commands and results

**The logs and probes of the first agent are gone** (the machine was restored; runs/nopreg/logs and out/nopreg did not come
back). Log numbers under 125400 named elsewhere in this folder cannot be opened. Everything below was run again on 6aea4703,
through `hrun nopreg <lane>`; a number names the log in runs/nopreg/logs.

| suite | result | log |
|---|---|---|
| test_hollow_nopreg.py | ALL OK, 18 SKIP (15 in WP-23's files, 3 in manager.py's), 4 s | 125408 |
| test_hollow_nopreg.py on a scratch merge with fp/wp23 (715c4054; merges without a conflict) | ALL OK, 3 SKIP (manager.py's), 6 s | 125734 |
| test_hollow_ufo.py | ALL OK, 67 s | 125948 |
| test_hollow_saves.py | 0 failures, 23 s | 130055 |
| test_hollow_safety.py, whole, unpatched | ALL OK, 102 s | 130118 |
| test_hollow_creative.py | all passed, 78 s | 130300 |
| test_hollow.py | **1 FAILED the first time**; the same tree then passed twice | 125413; 130436, 131411 |

**The failure in test_hollow.py**: "one of the hive walks from the gate to a deck-3 stand by its own action (... arrived after
None s, 17 legs)". The first run had a random hash seed; it passed with PYTHONHASHSEED=0 and 1, and with 0 on a copy with this
package's rule and let-go switched off (131011). It is intermittent and its cause is NOT found. Nothing links it to this package
(an alien's walk, no taking in it), but one pass with the rule off does not rule the package out. The tree is factory-next's own.

125719 (4 FAILED) is fp/wp23 alone with this branch's newer test: it lacks e23abb12 (the save cut short). 125734 is the merge.

## 6. Each refusal proved by a mutation

One line put back in a scratch copy, the suite run, it must fail. Run again on 6aea4703:

| what | caught | log |
|---|---|---|
| takeable 4, ufo.py 7, cantor.py 1 (12), then devices.py 3 and the let-go 4 (7) | 19 of 19 | 125431 (it stops at a line number of mine that had moved), 125622 |
| the let-go not called, in a real save (test_hollow_saves.py) | 11 checks fail | 131824 |

The first agent's larger set (22 + 18 + 2, and 18 of 19 of WP-23's lines) is its word only: those logs are lost and I did not
repeat the rest. Known to need two changes at once: the pool in `_pick_victim` (the one drawn is asked again).

## 7. Found on the way

1. **The index can say "not pregnant" of a pregnant woman** (needs.md 2, log 090011). This is why the picks out of the world ask
   her record too: the index alone, as the brief had it, would have let the raids and the ships take her.
2. **A damaged due date** (text, a list, NaN) raised after her device was already emptied and left her half freed. Fixed; tested.
3. **At a load no chunk is in memory, and `route.gate_spot` then answers with the gate's own height**: 61 where the land lies
   at 64 (the fixture's hive, log 091603). The let-go takes the land's height from the map, so she stands on the ground.
4. **F6 at a pregnant woman** says "The hive's ship is not ready." and may found a hive for nothing (needs.md 1).
5. **F6's own switch (`npc_admin op=pregnancy`) can make a captive pregnant while she is held.** The pause stays as the guard, as
   decided, and the next load lets her go.
6. KITD's question in alloc.py never sees anyone out of the world (needs.md 5).

## 8. Deviations

- **`takeable_id`**, a second function the brief does not name: for the reason in 7.1.
- **The let-go covers every way of being held**, not only devices: pen, loose in the halls, cord, crown, stand, ship's rack,
  beam, pad, an order or a move under way.
- **manager.py's `take`, `abduct_record` and `ufo_check` are not changed** ("restore only"): the lines are in needs.md 1. The
  brief allowed `_pick_victim` or `abduct_record`; it is in the pick.
- **Three small runs outside hrun** by the first agent.

## 9. For the verifier and the coordinator

- test_hollow_safety.py is green whole and unpatched now (needs.md 3 is closed by the preview). Its log shows a caught
  AttributeError, perception.py:72 `'float' object has no attribute 'get'` (4 times); no check fails on it; not looked into.
- **For the coordinator to decide**: a Mask's lure speaks as "your daughter" / "Mother" (alien_actions.py 3047-3049) and the memory
  loom weighs a captive's grown daughter (dev_memory.py 192). I read these as people's family ties; the decision's word
  "offspring", read strictly, covers them. dev_berth.py's docstring still says "a pregnancy waits" (WP-21b's).
- **Until WP-23 merges the rule is not whole**: a unit can still take a pregnant woman, one just let go at the gate included.
- **test_hollow_cantor2.py's three failures are timing and the preview's own**: the same three on factory-next itself (4bf2378,
  timed lane, log 103650: 4.53 and 4.35 ms against 3.0). `integ` has them (its more_from_coordinator.md).
- WP-23's branch has every line of for_wp23.md, and one more of its own (a Mask she walks after already), which the test drives.
- doc_delta.md's entries 4 and 5 describe WP-23's files: apply them with or after its merge.
- Scratch trees for the proofs are removed by their scripts.
