# WP-14 post-merge fix 2 (fp/wp14r3): the town-watch flakes and births clear of hives - builder report

Branch `fp/wp14r3` (worktree `.claude/worktrees/fp-wp14r3`), from `fp/wp14-r2`'s head `8b5c1c3` (5 commits on the trunk
`factory` 380301b). Every run through `plan/bin/hrun wp14r3 ...` (launched by `out/wp14r3/lane_wait.sh`, which waits until
either heavy lane is free and then calls hrun - both lanes were held for long stretches by other packages' runs, one a
40-minute browser tour); logs in `runs/wp14r3/logs/`; chains, the base tree and the mutation trees in `out/wp14r3/`.
owncheck against `factory` 380301b with `runs/wp14r3/allow.txt` (WP-14's file list, `runs/wp14/allow.txt`). Files edited:
`tests/test_hollow_town_watch.py`, `sentient/sim/npcs.py` (not `tests/test_hollow_plan_msg.py`: none of its checks needed
anything).

Inputs read: plan.md (WP-14, 0-0.4, 4, 5, 9 C1, App. C), decisions.md (with the new "No pregnancy and no birth anywhere in
the Hollow"), `runs/wp14/postcheck.md`/`.json`, `postverdict.md`, `postfix_report.json`, report.md section 7, the checker's
probes `out/wp14-cf/probe/cf_flake_diag.py`, `cf_flakeC.py`, `cf_c1_attack.py` (scene SD: the newborn) and its NOTES.md.

## 0. Work list and state

| # | item (postcheck) | state |
|---|---|---|
| 1 | 3.1 finding 4: `sec_minors`' last check (far behind on a raw coordinate; the "out" spot an enclosure) - test only | done |
| 2 | 3.2 N1: `sec_minor_founded`'s girl out of the world from any town's records - test only | done |
| 3 | 3.3 N2: `sec_minor_reload`'s grown control a man, his record printed - test only | done |
| 4 | 3.4 N3 + decisions: a due pregnancy waits while its mother stands in a hive or its pad; `_birth` never sets the child at a mother's place inside one (`sim/npcs.py`) + tests | done |
| 5 | acceptance (town_watch x10, plan_msg, test_hollow, npc_life, npc_states, route, creative, smoke), mutations, owncheck | done, all green on `de54ee0` (3.2, 4) |

## 1. Commits (each signed - `gpgsig` checked after each - and ending with both attribution lines)

| commit | what |
|---|---|
| `1ac61a2` | npcs: no birth in one of the Hollow's hives or its pad; a child never set at a mother's place in one (finding 4 / N3 and the decision) |
| `56095b9` | test_hollow_town_watch: the three flakes fixed at their cause; no one born in a hive or its pad (findings 1-3 and the new section) |
| `3e94925` | test_hollow_town_watch: the follower's way out and the mother's walk clear are walks the land allows (two weaknesses this branch's own runs showed) |
| `ac9d026` | test_hollow_town_watch: the follower held from the cold too; her actions printed (she was on Follow for 3 of 230 ticks, warming herself on a winter's day) |
| `ff7df47` | test_hollow_town_watch: no one out on an expedition acts a part (N2's cause) |
| `3878d96` | test_hollow_town_watch: no one an expedition has, or is mustering, acts a part (meant for the founding section's failure - a misreading, see 2.5: its guild-wide part is undone in `de54ee0`) |
| `de54ee0` | test_hollow_town_watch: actors stand where they are put; a fright at the gate cut short (the founding failure's real cause, the actor shortage `3878d96` made, the follower's fright - 2.5) |

## 2. The four items: what was wrong, what changed, the proof

### 2.1 Finding 1 (test only): `sec_minors`' last check

**Cause (the checker's, confirmed by reading):** the "far behind" step set the follower at a raw coordinate (gate spot + (220,
0, 40) at the gate's height) - inside the land or in a one-cell pocket, so a situation look in the ~20 ticks before the
catch-up made her "trapped" (b 0.41-0.45) and she called for help in the final phase instead of following; and the land
round the player's "out" spot is a hollow the enclosure look counts as a small room with gaps (127-142 cells, < `CAP` 420).

**Change:**
- far behind is now a place to stand on the open ground (`ground_spot` -> `nav.nearest_ground`: nothing overhead, a way to
  walk off; its chunks loaded first), 224 m off on one of five bearings, clear of every hive and pad; the check prints it;
- in the final phase her belief that she is shut in is cleared on every tick (`young.situ = None`,
  `young.d.pop("captive")`, `mgr.captives.discard`), as her fear already was;
- (`3e94925`) my own runs then showed a second weakness of that phase: she followed on hundreds of ticks yet stood 6-7 m
  short of the player (`[1018-1019, 58.5, 302-303]` with the player at `[1025-1027, 57-58, 302-305]`: a ledge she cannot get
  down) and needed up to 512 of the 1200 ticks to stay within the check's 8 m for 40 ticks. The player's spot out there is
  now on the open ground 20-28 m beyond the gate spot, the first of seven bearings/distances that the game's own path search
  (`nav.PathSearch`, as `Action.go` uses) reaches from the gate spot; the check prints the spot;
- (`ac9d026`) a third: on a winter's day she went off to warm herself (Follow on 3 of 230 ticks) - the cold is held off in
  the phase as her fear is, and her actions are counted and printed;
- (`de54ee0`) a fourth: at the gate spot, a dozen metres from the Hollow's own about the gate, she took fright and ran -
  the fright is cut short, with the brain's own cooldown (2.5, item 3).

### 2.2 N1 (test only): `sec_minor_founded`'s girl out of the world

**Cause:** `away_one(tid)` looked only at the start town's records, and after 200 ticks with the player at the town's centre
every one of them can be in the world -> None -> the section stopped at its precondition (3 of the checker's 19 runs).

**Change:** `away_one(tid=None, exclude=())` takes her from any town's records, the town farthest from the player first (no
activation pass reaches her there, `ACTIVE_RADIUS` 72 m), skipping the Hollow's, the party, expeditions, capsules, the dead,
the travelling, the pinned, the resuming and the displayed. Her age and last place are now set just before
`NPCManager.activate` (they were set ~240 ticks earlier, and her town's background job may write her index record - `age`,
`pos`, `pos_valid` are in its update - meanwhile). The precondition stays a loud check; the activation check prints her id,
town and age. Seen: n780 of town t37, brought into the world at the gate spot, 0.0 m, age 15.0. (The same section's other
failure found in this branch's runs - a young one 137-140 m off at the founding tick - is 2.5, item 1.)

### 2.3 N2 (test only): `sec_minor_reload`'s grown control

**Cause, found here (the checker's guess - the hive taking a woman of 30 - was not it, or not all of it):** with the control a
man, N2 came back once (`105212_28774`, HS=5 on `3e94925`): "back 46 m from where he was saved, first in the world at tick
86", his index entry `pos_valid: False` with a place 46 m off before he came in. That is `sim/explorers.py`'s
`_activate_member`: it clears `pos_valid` and brings an expedition's member into the world beside the expedition's leader,
and the NPC manager's activation pass leaves expedition members to it - and the explorers' guild knows the Singing Ossuary
since `sec_back` ("its explorers' guild knows the place"). `young_folk` picked people out on an expedition as actors.

**Change:** `young_folk` (every section's actors) passes over anyone an expedition has - out on one (`d["exp"]` or the
index's `exp`; `ff7df47`), or a member of one still mustering (`explorers.expedition_of`: its people are in `by_member`
before `exp` is set at departure; `3878d96`). An expedition takes only the free of 16 to 68 (`explorers._free`), so an
actor set to 15 or taken into the party is never taken after. (`3878d96` also passed over the whole guild, `is_explorer`,
on a misreading of the founding section's failure; that part is undone in `de54ee0` - 2.5.) The control is a man
(`actors_and_man`: two actors and the first man about) - a woman of 30 left standing in a
courtyard across a save is the hive's to take (`target_ok`), which is the hive's rule, not the minors'; the failure message
prints his index record (`state, ax, taken, pos, pos_valid, sex, alive, resume, exp, loc`), the tick he first came into the world and
whether he is in it. When nobody fit is about the player (the new section, before it, works by a hive 800 m from the start
town), the actors come from the start town (`to_start_town`, as `sec_minor_founded` starts). Seen: back at tick 18, 0.0 m,
`{'state': 'active', 'ax': None, 'taken': None, 'sex': 'm', ...}`.

### 2.4 Finding 4 / N3 and the decision (boundary, `sim/npcs.py`)

**Confirmed first, on the base code:** the base tree (`out/wp14r3/before` = `git archive 8b5c1c3` + this branch's test) runs
the new section red (`102416_15094`): a birth queued for a woman standing in the Singing Ossuary's courtyard came there
(births 1), and `npcs._birth` called for a mother standing in the courtyard set the child at her place inside the hive (0 m
off, not clear) - the checker's SD scene and the decision's rule unmet.

**Change (`1ac61a2`):**
- `NPCManager.hive_or_pad(pos)`: the living hive whose compound, halls or pad (`route.MINOR_PAD`) hold pos - the per-hive
  circle first (`HollowManager.minor_zones`, the test `_minors_out` makes), then `route.minor_hive`; `clear_of_hives(pos)`
  (in doubt: not clear); `birth_waits(n)`.
- The wait at its source: `_update_npc`'s five-second look queues a due birth only when `not self.birth_waits(n)` - while
  she stands in a hive or its pad (anyone: a loose captive, a visitor; one held in a device has no such look there,
  `devices.update_held`, so none comes while she is held) her pregnancy stays on her, as it is, saved with her, and comes at the first
  look after she is clear. The queued event now carries her pregnancy (`"preg"`).
- The wait at the queue (`_birth_held`, in `step`'s drain): a birth queued by another path for a mother in the world who
  stands there - `sim/travel.py`'s `_settle_companions` (one come due on the road, queued at a journey's end before a hive's
  gate; travel.py is not this package's file), a background life's birth for a woman come into the world since, a step into
  the pad in the very tick - is held: her pregnancy goes back on her as it was (or, from an event without one, due at the
  event's time) and into the index (`preg`), and the five-second look brings it once she is clear. A mother out of the
  world is not "standing" anywhere: her background life is her town's (the Hollow's own - `ax` - are not in it, and a child
  born there is brought into the world by `activate`, which keeps anyone under 18 out of a hive).
- The child's place: `_birth` sets the child beside her mother only when `clear_of_hives(m.pos)`; else she stays where
  `activate` put her (her home, or the gate spot if that lies in a hive or its pad).
- Untouched, as told: never taking a pregnant woman and the old save's let-go (another package's).

**The test (`sec_birth_clear`, a new section after the founding one; `56095b9`, `3e94925`):** a woman of the world is set
in the Singing Ossuary's courtyard a few ticks before a five-second look (her time inside short: a woman walking in is the
hive's to take - the free check fails loud if anyone takes, holds or carries her). (1) A birth queued for her there, as
travel's arrival queues one (her pregnancy off her body, the event in the queue - the queue is a recording list): no birth,
her pregnancy back on her, due; the look while she stands there leaves it on her, never even queued. (2) On the open ground
in the pad outside the walls (a look there too): the same. (3) She walks clear by her own GoTo (a short walk on the open
land, the path the game's search finds; her fright, shut-in belief and the cold held off on the way, as the other sections
hold their walkers): the child comes at the first look after, and in that very tick stands beside her (0.0 m), clear of
every hive and pad; the browsers never see a newborn in a hive or pad (the send wrapped). (4) `npcs._birth` called for her
standing in the courtyard: the child stays where `activate` put her (her home, ~800 m off), clear. Her home's chunks are
loaded at the look (far from the player they are let go every 200 ticks, and a child whose home is not loaded is never
brought into the world).

### 2.5 Three more weaknesses this branch's own runs showed (test only, `de54ee0`)

The ten-run series on `3878d96` (`out/wp14r3/chains/master4.out`) went red in four of ten: HS=1, HS=3 and both unset
runs. Each cause was found before changing anything - one probe (`out/wp14r3/probes/probe_flee.py`, run through hrun) ran
the sections up to the founding one, printed every Flee/Shelter/Follow start of a follower or anyone under 18 (with her
fear, its sources and the threat), who was about before `sec_minor_out` and why each was or was not an actor, and every
jump of more than 20 m of the founding section's actors with its call stack (a property on their class); it reproduced the
founding failure on its first run (`113148_16948`).

1. **The founding section's young one 137-140 m off** (`112204_13538`, `112321_14142`; `110344_3553` before): the section
   set its actors' places and only then ended what they were doing - and the end of a sitting puts a sitter back at the
   seat's stand spot (`ai/actions.py`, the sitting action's `stop`: `npc.pos = [st...]`). The probe's stack: `sec_minor_founded`
   -> `br.finish` -> `act.stop` -> `npc.pos = ...`, n482 from the pad back to `[669.5, 58.0, 1028.5]`, her bench in Port
   Westgate, before the hive grew. So `3878d96`'s reading (an expedition mustering) was wrong. Change: `stand_at(o, q)`
   ends what someone is doing first (as `NPCManager._minors_out` does, "a sleeper's own stop puts her back by her bed"),
   clears sleeping/sitting, then sets the place - used wherever a section sets someone down (`sec_minor_travel`,
   `sec_minor_noise`, `sec_minor_out`, `sec_minor_founded`, `sec_minor_reload`; `sec_birth_clear` already did it in that
   order).
2. **`sec_minor_out` with one actor** (`111048_7620`, HS=1): `3878d96`'s guild-wide exclusion left one person at the
   Ossuary (the travellers are the actors there). Change: `young_folk` leaves out only an expedition's people (2.3);
   `sec_minor_out` takes the travellers as a rule and, when fewer than three are about, people of the start town by day
   (`to_start_town`, `actors`), set down in the courtyard as the others are.
3. **`sec_minors`' last check: the follower's fright** (`111351_9721`, HS=3: 25 m from the player after 1200 ticks, Flee on
   553): she waits at the gate spot, a dozen metres from the Hollow's own about its gate (the probe: Shelter refused, then
   Flee from n991/n996, species `hollow`, 12-14 m off, her fear 0.78-0.87 within the tick, sources "Juliia frightens me",
   "one of the Hollow"). The town watch's sight of them (`town_watch._saw_alien`, the mind's dread of them) raises her fear
   within the tick, before her brain picks, so her fear held down after each tick could not stop it - and Flee is never
   dropped half-way and runs toward her home if that lies away from them. Every run of the last two series fled at the
   start of the phase - for 7 to 553 ticks, 190-250 in twelve of the eighteen - and the green ones passed because the flight went
   the player's way (Follow on as few as 15 of 290 ticks).
   Change: in that phase the fright is cut short (`br.finish`) and not taken up again for a while (the brain's own
   `cooldown`, 20 s); the count is printed. What the check proves is untouched: nothing holds her (`follow_hold` None),
   she comes after the player on Follow to within 8 m and stays there two seconds, and she is never in the hive.

## 3. Runs (hrun wp14r3; logs in `runs/wp14r3/logs/`)

### 3.1 While building

| run | result |
|---|---|
| `101420_9166` town_watch (first version) | stopped by me while it waited behind the tour on lane 23 (rc 143, never started) |
| `102257_11604` town_watch (first version) | FAIL 2: the walk-out's child was never brought into the world (her home's chunks, 800 m off, let go by `Session._maintain_chunks` before the look); `sec_minor_reload` found 1 person, no man (the new section had left the player by the Ossuary). The rest green: far behind on the ground 222 m and caught up to 0.1 m, the follower 6.1 m after 228 ticks, the girl of t37 at the gate spot, the section's courtyard/pad/`_birth` checks |
| `102416_15094` town_watch, **base code** + this test | FAIL 5 as expected: the birth in the courtyard (births 1) - so no pregnancy left for the pad and walk-out checks - and the child at her mother's place inside (0 m, not clear); + the reload's actor shortage of that first version |
| `102708_16170` town_watch (home loaded at the look, player put back) | FAIL 1: the section green (the child beside her 0.0 m, clear; `_birth` left her 781 m off) but the walk-out took 699 of 700 ticks; `sec_minor_reload` found no one (the founding section's actors let go, the player put back by the new hive beyond the town's reach) |
| `103508_17523` town_watch (`56095b9` content) | ALL OK, 91 s: far behind 222 m on the ground, caught up 2.4 m; follower 1.4 m after 230 ticks; girl of t37 at the gate spot; birth section green (walk-out 199 ticks, child 0.0 m, clear); the man back at tick 18, 0.0 m |
| `103744_20170` test_npc_states (this `npcs.py`) | ALL OK, 35 s - the base game's own birth check ("and in time the baby comes (1 children)") |
| `103819_20399` town_watch HS=1 (`56095b9`) | ALL OK, 107 s; but the follower needed 512 ticks (7.2 m) |
| `104007_21756` town_watch HS=2 (`56095b9`) | FAIL 1: the walk-out never got clear in 700 ticks (goto 448, warm_up 243: from the gate's sunken approach, on a winter's day) -> `3e94925` |
| `104144_22300` town_watch HS=3 (an intermediate, uncommitted content) | ALL OK, 98 s; the follower 6.3 m after 509 ticks, short of the player at the same ledge -> `3e94925` |
| `104646_25262`, `104805_26665`, `104930_27531`, `105051_27994` town_watch HS=1-4 (`3e94925`) | ALL OK x4 (77-84 s): follower 5.3/1.0/7.2/2.8 m after 357/290/230/250 ticks - but on Follow for only 266/38/3/7 of them (warming herself) -> `ac9d026`; walk-out 99/299/199/199 ticks, child 0.0 m, clear; the man back at tick 18, 0.0 m |
| `105212_28774` town_watch HS=5 (`3e94925`) | FAIL 1: N2 with a man - back 46 m off at tick 86, `pos_valid: False` (an expedition's member: sim/explorers.py) -> `ff7df47` |
| `105920_32125`, `110049_2327`, `110216_2866` town_watch HS=1-3 (`ff7df47`) | ALL OK x3 (88-89 s); the follower now on Follow most of the phase (235 of 305 ticks in HS=1) |
| `110344_3553` town_watch HS=4 (`ff7df47`) | FAIL 1: `sec_minor_founded` - the one of 15 set in the new hive's pad was 140.4 m from its gate spot at the end of the founding tick (clear of the hive and pad, so not the minors' rule). Read then as a catch-up to an expedition's leader (a member still mustering is in `explorers.by_member` before `exp` is set) -> `3878d96`; the probe later showed the real cause (2.5, item 1) |
| `110507_4965`, `110632_5633`, `110750_6274`, `110912_6841` town_watch HS=5, 7, 11, 13 (`ff7df47`) | ALL OK x4 (78-89 s) |
| `111048_7620` town_watch HS=1 (`3878d96`) | FAIL 1: "three people and three places in the Singing Ossuary's courtyard (1, 3)" - the guild-wide exclusion (2.5, item 2) |
| `111223_8601` town_watch HS=2 (`3878d96`) | ALL OK |
| `111351_9721` town_watch HS=3 (`3878d96`) | FAIL 1: the follower 25.0 m from the player after 1200 ticks, Flee on 553 (2.5, item 3) |
| `111523_10781`, `111649_11643`, `111808_11959`, `111930_12503`, `112047_12949` town_watch HS=4, 5, 7, 11, 13 (`3878d96`) | ALL OK x5 (77-86 s); in each the follower fled at the start of the last phase - for 7, 14, 105, 190 and 250 ticks (Follow on 17 of 290 in the last) |
| `112204_13538`, `112321_14142` town_watch unset x2 (`3878d96`) | FAIL 1 each: the founding section's young one (the follower of 17.99, then the one of 15 in the pad) at `[669.5, 58.0, 1028.5]`, 137.3 m off (2.5, item 1) |
| `113148_16948` probe (`out/wp14r3/probes/probe_flee.py`, unset) | reproduced the founding failure on its first run with the stack of the jump (`br.finish` -> the sitting action's `stop`); the follower's Flee from the Hollow's own at the gate; who was about before `sec_minor_out` |
| `114032_23458` town_watch HS=3 (the `de54ee0` content, before committing) | ALL OK, 74 s: the follower 5.2 m from the player after 164 ticks, Follow on 150, one fright cut short (at tick 0); three actors at the Ossuary; the founding's young all at the gate spot (0.0 m) |

### 3.2 Acceptance on the final code (`de54ee0`)

All through `hrun wp14r3 heavy`, one at a time (`out/wp14r3/chains/master5.out`; `master.sh` runs them in a row behind
`lane_wait.sh`).

**`tests/test_hollow_town_watch.py`, ten in a row - all green:**

| run | PYTHONHASHSEED | result | the follower's last phase | far behind | Ossuary actors | founding tick: the young from the gate spot | walk-out (birth) | the man after the reload |
|---|---|---|---|---|---|---|---|---|
| `114317_24860` | 1 | ALL OK, 80 s | 4.7 m after 166 ticks, Follow on 145, 1 fright cut | 222 m -> 2.6 m | 3 | 0.0 / 0.0 / 0.0 m | 299 ticks (23 clear), child 0.0 m | 0.0 m, tick 18 |
| `114439_25411` | 2 | ALL OK, 77 s | 6.0 m after 183, Follow 157, 1 cut | 222 m -> 6.6 m | 3 | 0.0 / 0.0 / 0.0 m | 199 (53 clear), 0.0 m | 0.0 m, tick 18 |
| `114557_26446` | 3 | ALL OK, 76 s | 4.8 m after 190, Follow 146, 1 cut | 222 m -> 5.8 m | 3 | 0.0 / 0.0 / 0.0 m | 299 (34 clear), 0.0 m | 0.0 m, tick 18 |
| `114714_27853` | 4 | ALL OK, 72 s | 5.2 m after 145, Follow 145, 0 cut | 222 m -> 0.0 m | 3 | 0.0 / 0.0 / 0.0 m | 99 (18 clear), 0.0 m | 0.0 m, tick 18 |
| `114828_28204` | 5 | ALL OK, 89 s | 4.7 m after 179, Follow 146, 1 cut | 222 m -> 0.1 m | 3 | 0.0 / 0.0 / 0.0 m | 299 (19 clear), 0.0 m | 0.0 m, tick 18 |
| `114958_29240` | 7 | ALL OK, 83 s | 4.6 m after 159, Follow 145, 1 cut | 222 m -> 1.4 m | 3 | 0.0 / 0.0 / 0.0 m | 199 (14 clear), 0.0 m | 0.0 m, tick 18 |
| `115123_30457` | 11 | ALL OK, 92 s | 4.4 m after 179, Follow 143, 1 cut | 222 m -> 2.0 m | 3 | 0.0 / 0.0 / 0.0 m | 199 (4 clear), 0.0 m | 0.0 m, tick 18 |
| `115256_31233` | 13 | ALL OK, 80 s | 4.9 m after 172, Follow 146, 1 cut | 222 m -> 4.4 m | 3 | 0.0 / 0.0 / 0.0 m | 199 (16 clear), 0.0 m | 0.0 m, tick 18 |
| `115418_31852` | unset | ALL OK, 78 s | 4.7 m after 160, Follow 146, 1 cut | 222 m -> 0.1 m | 3 | 0.0 / 0.0 / 0.0 m | 299 (44 clear), 0.0 m | 0.0 m, tick 18 |
| `115538_32506` | unset | ALL OK, 73 s | 4.7 m after 160, Follow 146, 1 cut | 222 m -> 0.1 m | 3 | 0.0 / 0.0 / 0.0 m | 199 (19 clear), 0.0 m | 0.0 m, tick 18 |

(The one fright cut short is at the phase's first tick in every run that has one: she took fright as the player came out.)

**Fails before:** the base tree (`out/wp14r3/before` = `git archive 8b5c1c3` + the final test) - `120301_4066`, FAIL 4,
exactly the new section: (1) "births: 1" in the courtyard, her pregnancy not back on her; (2) and (3) with nothing left to
come; (4) the child at her mother's place in the courtyard (0 m off, clear False). The other 91 checks green there - the
test's other changes stand on the old code too.

**The other suites** - all green:

| run | suite | result |
|---|---|---|
| `120422_4486` | `tests/test_hollow_plan_msg.py` | ALL OK, 18 s (67 checks) - its intermittent stamp-queue check (a known red, not mine) did not show |
| `120441_4618` | `tests/test_hollow_route.py` | ALL OK, 8 s (75 checks) |
| `120448_4709` | `tests/test_hollow_creative.py` | all checks passed, 44 s |
| `120535_5177` | `tests/smoke_server.py` | all good, 14 s |
| `120549_5347` | `tests/test_npc_life.py` | ALL OK, 68 s (15 checks: a game day of a town's life) |
| `120658_6101` | `tests/test_hollow.py` | ALL OK, 149 s (105 checks) |
| `120931_7662` | `tests/test_npc_states.py` (the base game's pregnancy and birth: "never for a child", "a woman set to 85% along", "slower on her feet", "and in time the baby comes (1 children)") | ALL OK, 33 s |
| `120444_4662` | `tests/test_hollow_words.py` (light) | rc 0, 4 s |

owncheck (`plan/bin/owncheck.py --base 380301b --head fp/wp14r3 --allow runs/wp14r3/allow.txt`): CLEAN (4 files: WP-14's
`manager.py`, `npcs.py`, `test_hollow_plan_msg.py`, `test_hollow_town_watch.py`; this fix's own diff from `8b5c1c3` is
`npcs.py` and `test_hollow_town_watch.py` only). Every commit signed (`gpgsig`) and ending with both attribution lines.

## 4. Mutations (scratch trees `out/wp14r3/mut/<name>`, built by `out/wp14r3/mkmut.py` from the worktree; never the worktree)

Built from `de54ee0` (`git archive HEAD` + the worktree's files, then one guard turned off); each run through
`hrun wp14r3 heavy` (`master5.out`). Each tree goes red exactly where its guard is the one at work, and nowhere else
(the other 92-94 checks green):

| tree | guard off | expected red | result |
|---|---|---|---|
| MW1_look | the wait at the five-second look (`_update_npc` queues a due birth wherever she stands) | (1) and (2): "never even queued" (the queue's hold still stops the birth) | **RED x2** (`115835_450`): (1) "queued again: [(6156, 'n481')]; births: 0"; (2) "queued: [(6256, 'n481')]; births: 0" - the look queued her birth in the courtyard and in the pad, the queue's hold kept it from coming |
| MW2_queue | the wait at the queue (`_birth_held` skipped) | (1): the queued birth comes in the courtyard - and after it (2) and (3) have no pregnancy to test | **RED x3** (`115957_3007`): (1) "births: 1", her pregnancy not back on her (due False); (2) and (3) with nothing left to come (no child after 700 ticks) |
| MP_place | the child's place (`_birth` sets her at her mother's place wherever that is) | (4) | **RED x1** (`120136_3683`): "the child stays where NPCManager.activate put her ([990.5, 55.0, 304.5], 0 m off; clear False)" - at her mother's place in the courtyard |

## 5. Deviations from the coordinator's notes, with reasons

1. **Finding 1, the "out" spot.** The notes offered either clearing her captivity every tick in the final phase or an "out"
   spot whose flood fill reaches `situation.CAP`. I did the first (and far behind on a place to stand, as told), and chose
   the out spot by reachability instead of by the flood fill: the first of seven bearings/distances 20-28 m beyond the gate
   spot on the open ground that the game's own path search reaches from where she waits. The land there has ledges a walker
   cannot get down; short of one she stood 6-7 m from the player however much she followed. A spot that only reaches CAP
   would not have fixed that.
2. **Three more holds in that phase than the notes named**, each for a cause this branch's runs showed and each printed in
   the check: the cold held off (`ac9d026`: on a winter's day she warmed herself and was on Follow for 3 of 230 ticks), her
   actions counted, and a fright at the Hollow's own about the gate cut short with the brain's own cooldown (`de54ee0`, 2.5).
   None of them touches what the check proves: `follow_hold` releases her, she comes after the player on Follow, she is
   never in the hive.
3. **The other sections' actors** (not in the notes): no one an expedition has acts a part (`ff7df47`, N2's cause), and
   everyone a section sets down stands where they are put (`de54ee0`: a sitting's end put a sitter back on her bench). Both
   are test-only and apply to every section that picks or places actors.
4. **The birth wait in two places.** The notes describe the wait at the source (a due pregnancy waits while she stands in
   a hive or its pad). I also hold a birth already in the queue for a mother standing there (`_birth_held`), because
   `sim/travel.py` (not this package's file) and the background merge queue births by other paths; a test checks it (1).
5. **Acceptance extras:** `tests/test_npc_states.py` (the base game's own pregnancy and birth check) run as well as
   `tests/test_npc_life.py`; the base tree (8b5c1c3 + this test) run to show the new section fails before.
6. **`3878d96`** carried a wrong reading of a failure (2.5). It stays in the history, as committed; `de54ee0` undoes its
   guild-wide part, and both commit messages and this report say so.

## 6. Notes for the verifier and the coordinator

1. **How each flake's cause was found.** The founding section's (2.5 item 1) is proven: the probe's stack shows the
   sitting action's `stop` putting the girl back on her bench. N2's (2.3) is read from the evidence - his index place
   46 m off and near the Ossuary, `pos_valid` False, in the world first at tick 86: `sim/explorers.py`'s `_activate_member`
   brings an expedition's member in beside its leader and clears `pos_valid`; a background merge would have put him back in
   his town, 800 m away - and in every run since `ff7df47` the man is back at tick 18, within 0.2 m; no probe caught that one in
   the act. `3878d96`'s reading of the founding failure (an expedition mustering) was wrong and is undone (2.5, 5.6).
2. **The follower's fright is the world working, not a defect**: a girl of 15 told to wait at a hive's gate spot stands a
   dozen metres from the Hollow's own about its gate, and she takes fright and runs (Flee toward her home when that lies
   away from them). The test cuts it short because its check is about the hold. If the design wants a waiting follower to
   keep her nerve there, or to wait farther out, that is a rule of its own (the gate spot is `route.gate_spot`: the gate's
   outside drawn out until clear of the hive and `MINOR_PAD` + 1.5).
3. **The rest of the decision is untouched, as told**: never taking a pregnant woman and the old save's let-go are another
   package's. Until then, a woman taken while pregnant keeps her pregnancy while held in a device (no five-second look
   there; her due date moves on in a stasis rack alone); one loose in a hive or its pad now has no birth until she is clear.
4. **`sim/travel.py`** (not this package's file) still queues a birth come due on the road at a journey's end; the queue's
   hold covers it before a hive's gate (`_birth_held`; check (1) queues the same event). Nothing there changed.
5. **(Closed by repair 1, section 7.) A base-game race, not changed here (beyond this package):** a birth from a town's background life is merged into the
   queue for a mother who may have come into the world meanwhile; if her active body still carries the pregnancy, `_birth`
   makes the child from the event and her own five-second look can later make a second. In a hive or its pad the hold now
   keeps only her own pregnancy (one birth); elsewhere it is as before.
6. **Words suite:** `sim/npcs.py` and `tests/` are outside its scan (it covers `sentient/hollow`, `web/js/hollow`, the
   Hollow's textures section and the Hollow docs); it ran green (`light`). Nothing of the Hollow's own text refers to
   pregnancy or birth (decisions), and this fix adds none there - which is also why nothing goes into `docs/hollow.md`
   (`doc_delta.md`).
7. **Known reds not mine** (the coordinator's list) did not need to be run; any that showed in the suites I ran are listed
   in 3.2.
