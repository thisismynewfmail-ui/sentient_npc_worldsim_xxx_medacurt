# WP-14 post-merge fix 2 (fp/wp14r3 at de54ee0): verdict FAIL

Verified against factory 3756b6c. The same object is in `verdict.json`. Log ids are files in
`/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp14r3-v/logs/`; `batch/...` is
`/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp14r3-v/run2/batch/`; the probes are in
`/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp14r3/verify/`.

## Findings

### 1. A birth to a woman the Hollow is holding (content boundary)

A child can still be born to a woman while the Hollow holds her in its hive. A town's background life is worked out by a separate job. Anyone the Hollow has (index `ax`) is left out when the job is sent, but nobody checks again when it comes back. If the Hollow takes a pregnant woman while the job is out, and she falls due in the stretch it covers, `_merge_bg` queues the birth. She is out of the world, so `_birth_held` lets it through: the child is registered and announced while she is a captive. Her index entry keeps the pregnancy, so a second child comes from it later. This is rare, and those lines are the same on the base, but it is the rule this package puts into this file. fp/nopreg would close it at the taking; that is not merged yet and does not touch npcs.py.

**Evidence.** sentient/sim/npcs.py:5730-5731 queues the birth unchecked; the death branch right below it (5732-5735) skips anyone with `ax`. On de54ee0: v_birth_probe.py VC (log 123217_17648), "Chloe welcomed a baby: Adrian Kowalski." while she was held in the hive. v_birth_probe2.py P1 (090416_7146): one birth while she was held, one more once she was out, so two children from one pregnancy.

**Fix.** In `_merge_bg`'s birth branch, before the append: `if (self.index.get(ev["mother"]) or {}).get("ax"): continue`, as the death branch does. Her pregnancy stays in the index and comes once she is free. P1c runs the same case with that line patched in: no birth while she is held, exactly one after. Add the case to sec_birth_clear.

### 2. A mother who waited and then leaves the world ends up with no child, or two (bug)

A mother who waited in a hive or its pad does not end up with exactly one child if she then leaves the world, for example because the player walks away. If nothing was saved while she waited, her town's life never brings the child; it comes only when she is next in the world. If a save came meanwhile, she has one child in her town's life and a second from the same pregnancy once she is back. The wait leans on two weak spots in older code. `sync_record` rebuilds the index entry from the last full dump of her body, which wipes the `preg` that `_birth_held` wrote. And `_birth` never takes the pregnancy off the written record of a mother who is out of the world; that one shows without any hive (U1).

**Evidence.** sentient/sim/npcs.py:570 rebuilds the index entry through `_summary` (469) from the last full dump of her body and so undoes line 5609; `_birth` (5514-5542) writes a mother's record with the pregnancy still in it. v_birth_probe3.py S4 (091414_23627), twice: she waited in the pad and left the world, her record pregnant, the index empty, no birth in six town jobs of ten minutes. v_birth_probe4.py (095418_13452): U2, waited and saved, one child in town and one more once she was back; U1, no hive involved, the same two. On the base the woman in the pad has her one child at once (091843_11895), so here it is the wait that exposes her to this.

**Fix.** Two lines, together. In `sync_record`, after `sm.update(self._summary(n.d))`: `sm["preg"] = n.body.pregnant`. In `_birth`, for a mother not in `self.active`, before her record is written: `if (mrec.get("body") or {}).get("pregnant"): mrec["body"]["pregnant"] = None`. With both patched in there is exactly one child (U4); with only the first there are still two (U3). Add the case to the suite.

### 3. The suite can cast someone it has as 15 as the mother (minor)

`sec_birth_clear` can give the pregnancy to someone the suite has as 15. It takes the first woman in `young_folk(400)`, a list of everyone of 12 or more, and sets her age to 28 if she is outside 18-45. The section before it has just set the first people of that same list to 15, 15 and 17.99. Nobody sees this in the game, but adults only is a hard line and a grown woman is easy to pick.

**Evidence.** tests/test_hollow_town_watch.py:1469 and 1481-1482 (the list: 1050). v_tw_ages.py runs the suite unchanged and prints every age it sets (093654_27114, hash seed 3): `sec_minor_founded: n481 (f) 36.47 -> 15.00`, then `sec_birth_clear: n481 (f) 15.00 -> 28.00`. In the world's own data she is 36, and the others it picks are grown too (n473 43, n480 22): the 15 is a part an earlier section gave her. But nothing in the pick keeps out a girl who really is 12.

**Fix.** Pick the mother with `o.sex == "f" and 18.0 <= o.age <= 45.0 and not o.sleeping` and drop the `set_age`. If the sections before also put the ages they changed back when they end, a grown woman is always about.

### 4. The pad half of the rule about the child's place has no test (minor)

Half of the new rule about where a child is put has no test. `_birth` must not put her at a mother's place in a hive or in its pad, but the suite only ever stands the mother in the courtyard. If the pad were dropped from that one place, the suite would stay green.

**Evidence.** v_tw_mut_live.py runs sec_birth_clear with one guard removed at a time (out/wp14r3-v/run2/batch/mut_live.log). VM6, the pad not counted for the child's place: GREEN. The other five (the look, the queue, the child's place altogether, the pad for the wait, the pregnancy lost while held) are each RED, and the untouched code is green before and after. The check is tests/test_hollow_town_watch.py:1642-1656 (`stand(court[0])`, 1645).

**Fix.** Repeat check (4) with the mother at `q_pad`: the child must not be at her place, and must be clear of every hive and pad.

### 5. The docs and a comment give a wrong reason (minor)

The docs text and the code comment say that a woman held in a device never comes due because `devices.update_held` runs no body tick. It does run one, for every kind but the stasis rack (`berth`), and she does come due while held. What is missing there is the five-second look, so no birth is queued. The behaviour is right; the reason given is wrong, and doc_delta entry 2 would carry it into docs/npc-mind.md.

**Evidence.** sentient/hollow/devices.py:2249-2271 (`_body`: `evs = b.tick(step, env, step / 50.0)`; only `k.stasis` returns before it, 2254), and the pause in `_let_go` moves her due date on for a stasis kind alone (1919-1928). v_birth_probe.py VD (123217_17648): let out of a frame at 590.3 with her pregnancy due at 583.3. The claim stands in sentient/sim/npcs.py:5589, runs/wp14r3/doc_delta.md:70-71 and report.md:107-108 and 290.

**Fix.** In the docstring and in doc_delta entry 2: "one held in a device has no such look there (`devices.update_held`), so none comes while she is held". Correct the two places in report.md the same way.

## Checked and right

- The five-second look: no birth while a due mother stands in a hive's courtyard, in its pad, in a hall on deck 1, just inside the pad's edge, or where a hive is founded round her. Just outside the edge the child comes (probes VE, VF, P4).
- The birth queue: a journey's end before a hive's gate, a background birth for a woman already in the world, two births in one tick. Each waits or comes as it should, and her pregnancy goes back on her (VA, VB, P6).
- A captive let out of a device after she came due has no birth until she is clear (VD). Saved and loaded while she waits: still hers, none in the pad, one once clear (P3).
- The child stands beside her mother, clear of every hive and pad, in the tick she is born (VA, VF, the suite's own checks).
- A birth in the world leaves nothing behind: one child, saved before it or not, also when the mother leaves the world at once or is taken after it (P2, S1-S3). `_birth` is the only place in the game that makes a child, and every path to it is the queue.
- The three test-only items are done as asked: a standable place far behind and her captivity state cleared on every tick; the girl from any town's records with the precondition still loud; a man as the grown control, his index record in the message. No check in the suite was loosened.
- All 12 commits read in full (7 here, 5 of fp/wp14-r2): each signed, both attribution lines, no .pyc, no model names. owncheck CLEAN against factory, 380301b and 8b5c1c3; the 7 change only sentient/sim/npcs.py and tests/test_hollow_town_watch.py.
- It merges onto factory 3756b6c without a conflict; nothing the trunk changed since 380301b touches these files or uses what the branch changed.
- Content boundaries: the branch adds nothing about pregnancy or birth to the Hollow's own code, strings or docs, and changes no picture or client text. Every old fragment in doc_delta.md exists where it says.
- While she waits she stays at full term and no further (npcs.py:1199 clamps it), and no birth can come in a ship's beam, on a sling or aboard: those return before the look (1185).

## Tests

| test | result |
|---|---|
| tests/test_hollow_town_watch.py, ten times on de54ee0 (Dec 19; PYTHONHASHSEED 1, 2, 3, 4, 5, 7, 11, 13, unset twice) | 10 of 10 green: 121923_12063, 122222_13281, 122337_13906, 122456_14276, 122708_15869, 122819_16416, 124345_22274, 124527_23095, 124715_24523, 125106_26804 |
| tests/test_hollow_town_watch.py again on Dec 23 under heavy load (hash seeds 1, 2, 3) | 3 of 3 green: 085253_9552, 085714_20893, 093654_27114 (the last through v_tw_ages.py, which runs it unchanged) |
| tests/test_hollow_plan_msg.py | green: 125307_28320 (Dec 19), 095052_12702 (Dec 23) |
| tests/test_hollow.py | green: 125326_28416 (Dec 19) |
| tests/test_npc_life.py | green: 092149_31877 |
| tests/test_hollow_route.py | green, 75 checks: batch/route.log |
| tests/test_hollow_creative.py | green, 85 checks: batch/creative.log |
| tests/smoke_server.py | green: 095911_25738 |
| tests/test_npc_states.py (the base game's own pregnancy and birth) | not finished: still waiting for a free lane when this was written |
| tests/test_hollow_words.py, the branch and the merged tree | green both: 085845_23951, 090338_5372 |
| Merged onto factory 3756b6c: tests/test_hollow_registry.py | 2 red, both its own speed checks (101505_30156, timed 101651_17172). The untouched trunk fails the same two under the same load (timed 101905_14684), so not this branch. |
| Merged onto factory 3756b6c: tests/test_hollow_town_watch.py (through v_tw_ages.py) | not finished: still waiting for a free lane when this was written |
| Merged onto factory 3756b6c: tests/test_hollow.py | not finished: still waiting for a free lane when this was written |
| Mutations of the new guards, sec_birth_clear in one world (v_tw_mut_live.py) | untouched code green before and after; VM2, VM3, VM4, VM5, VM7 red; VM6 green, so not tested (finding 4) |
| v_birth_probe.py, eight cases (123217_17648) | 7 hold; VC red: a birth to a captive (finding 1) |
| v_birth_probe2.py, P1-P6 (090416_7146) | P1 red: a birth to a captive, then a second child (finding 1). P1c, with the fix patched in: right. P2-P6 hold. |
| v_birth_probe3.py, S1-S4, the branch (091414_23627) and 380301b's npcs.py (091843_11895) | S1-S3 hold on both. S4 red on the branch: a mother who waited and left the world (finding 2); on the base she has her child at once, in the pad. |
| v_birth_probe4.py, U1-U4, the branch (095418_13452) | children from one pregnancy: U1 2, U2 2, U3 (half the fix) 2, U4 (the fix) 1 (finding 2) |
| v_birth_probe4.py, U1 and U2 on the base | not finished: still waiting for a free lane when this was written |
| v_birth_geom.py: does the quick circle test cover everything the exact pad test counts? | yes, in 18 real hives (3 sizes, 5 doctrines, two seeds): the pad's farthest corner lies 30 blocks inside the circle, and 60,000 points per hive asked both ways agree (110928_1317, 111138_29848) |
| owncheck.py against factory, 380301b and 8b5c1c3; signatures of all 12 commits | CLEAN; all signed |

## Notes

- Interim: the runs marked as not finished are still queued. They cannot change the verdict.
- Order: finding 1 first, it is a content boundary; then 2. Together they are a few lines in npcs.py plus their tests. 3 to 5 are small.
- Everything here was run on de54ee0 in two sittings, Dec 19 and Dec 23, the second on a heavily loaded machine. Hash seeds 4, 5, 7, 11, 13 and unset were run on Dec 19 only.
- factory-next already contains this branch, so the fixes have to be merged there again.
- With fp/nopreg: the pregnancy left on a mother's record (finding 2) would make its `takeable_id` refuse her as pregnant until she is next in the world.
- An older race that the builder names in report.md 6.5 remains: a background birth merged for a mother who has come into the world meanwhile can end in two children. Skipping the births of everyone whose index update `_merge_bg` already skips would close it. Optional.
- If `minor_zones` ever raised (a damaged hive record), every birth would wait and the error would be reported. That is the safe side.
- `sec_minors`: when none of its 7 candidate places can be reached, it falls back to the old choice without saying so. That can cause a false red, not a false green.
- Checks 2 and 3 of `sec_birth_clear` also go red if the hive takes the woman meanwhile, but their messages do not say so. In one of my 8 repeats in a single world she stopped answering walk orders in the pad, most likely for that reason. It never happened in a full run.
- One of my own probes shows nothing: P5, a newborn whose home lies inside a pad, never brought the child into the world.
