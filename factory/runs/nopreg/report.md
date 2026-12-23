# NOPREG - the Hollow never takes a pregnant woman (fp/nopreg)

Brief: runs/nopreg/coordinator_notes.md (no plan section) and decisions.md, "No pregnancy and no birth anywhere in the
Hollow". Base factory-next f43b66c, merged up to 4fbbcbe. Line numbers below are those of the branch's head.

## What it does now

- **`hollow.takeable(n_or_rec)`** (sentient/hollow/__init__.py:84): `target_ok` and not pregnant, for a person in the world, an
  index entry or a record. Whatever cannot be read is refused.
- **`hollow.takeable_id(npcs, nid)`** (:104): the same by id. In the world it asks her body; out of it the index entry AND
  her written record, because the entry can be behind the record (see "Found").
- Every place in ufo.py, cantor.py and devices.py that chooses or takes someone asks it (table 1).
- **An older save's pregnant captive is let go by the load** (manager.py `_heal_let_go`, `_let_go_at_load`, `_resumed`):
  - out of her device by its own release, reason "bound": quiet, what the device holds of her given back, no scar;
  - off a stand, a crown, a cord; out of a ship's rack or a pen; off the hive's orders and moves;
  - set down before the hive's gate at the land's height, free (`escaped`, "let go"); the hive's alarm stays as saved;
  - her pregnancy goes on from where it stood, put forward by the time she was held, once.
- The alien files are WP-23's. It has every line of runs/nopreg/for_wp23.md in its branch (a2c2763).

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
| devices.py:2043 `_place_from_capsule` | the player's canister at a device: asked before it is opened, so she stays in it ("It won't take her.") |
| devices.py:2076 `put` | a device's put in the world of one no device holds; so also the Sorting Maw's intake (dev_maw.py:97) |
| devices.py:2189 `put_record` | the same out of the world (index and record); so also `intake_record` |

`_pick_victim` with nobody refused uses the same single roll and makes the same choice as before: 200 of 200 in the test.

**KITD's 5b46884, in the preview since 11:00, took this package's text of `takeable` and of the three devices.py lines as it
stood** (its commit says so), so those lines are in the preview by its merge, and the two branches meet without a double. It
added two questions that were not mine to add: background.py:1090 `_refuse` (a move out of the world of one no device holds)
and alloc.py:1270 (the allocator plans nothing for her).

## 2. Call sites left, and why

**Women already the hive's** (the brief: these stay `target_ok`):

- alloc.py 1544, 1993, 2267, 2349, 2409, 2440, 2950, 2978; cantor.py 1298, 1420, 1602, 1711; background.py 1088;
  gallery.py 200, 238; devices.py 2091 (`_refuse`), 2172 and 2674; holds.py 1229 and 1996.
- `put`/`put_record` of one a device already holds: a refusal in mid-move would leave her nowhere.
- ufo.py `_aboard_victim`, `_aboard_record`, `_unload`, `_pending_intake`, `_recover`, `_orphan`: whoever is already taken. A
  save made in mid-beam or on the pad is covered: they go on only with someone the index still calls a captive, which the
  let-go ends (both are in the test, with the ships' own next step run after the load).

**background.py: not changed by this package.** It has no pick of anyone from outside; its moves are of the hive's own.

**Not a taking:**

- dev_memory.py 204: whom a captive loves, kept as material for a Mask's story. Whom a Mask lures is asked in WP-23's files.
- manager.py 1014 `_prefill`: women made on the spot for a new hive, never pregnant; `put_record` asks all the same.
- the Tow Tether in the player's own hand: the base game's collar path.

**Outside what this package may edit** (manager.py is "restore only" here). Nobody gets past these, because every caller asks
first; the lines are for whoever owns them:

- manager.py 1220 `take`: `not target_ok(n.sex, n.age, n.alive)` -> `not takeable(n)`
- manager.py 1260 `abduct_record`: `not target_ok(sm.get("sex"), sm.get("age"))` -> `not (takeable(sm) and takeable(rec))`
- manager.py 2503 `ufo_check` (F6): add after it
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

- **tests/test_hollow_nopreg.py** (new, on stand-ins): every path driven twice, with an adult woman who must be taken (else
  the check proves nothing) and with a pregnant one, by each place the game keeps it, who must be left byte for byte as she
  was. The let-go from each of 13 ways of being held, in a v1 hive and a factory hive, by the index, by the record and by both.
- **tests/test_hollow_saves.py**: the old save of the fixture, its women made pregnant in eleven ways of being held by the
  game's own functions, saved, checked in the files, loaded again.
