# WP-22 Cantor v2: second verification

Branch `fp/wp22` at `da99dbb`, Dec 23. **Verdict: FAIL**: 9 bugs, 1 content boundary, 4 minor.

- Eleven of the first verdict's fifteen findings are closed. Findings 4, 5, 7 and 9 are not.
- The repair broke two things: R7 and R8.
- Start with R1, R2 and R5. They concern women in kinds that are live today: worn out and never relieved, kept too long after the player's own sabotage, or left on the floor.
- R3 and R4 are already repaired on `fp/kits` (`2f68811`, `7dcaa31`, both in `factory-next`). Take those commits and build the next repair on top of them.
- KITS is changing `alloc.py` and `cantor.py` right now. Settle who repairs what before anyone starts.

R1 to R14 are my findings, 1 to 15 the first verdict's. `a<n>` is a probe in `runs/wp22/rv2/`; gh = game hour.

## The first verdict's fifteen findings

| finding | now | shown by |
|---|---|---|
| 1 wounds and ichor (F1(6)) | closed | a9: 500 random hives, no violation |
| 2 one draw a game day (D6) | closed here | a21; the device's own stamp is WP-21b's |
| 3 bookings drop exits | closed | the verifier's P1, P1b, P2 |
| 4 the Heart's gate out of the world | **open** | right for the Heart; every other kind: R3 |
| 5 false heart stops | **open** | the four false stops are gone, a true one is now swallowed: R8 |
| 6 rolls per decision | closed | a11, a18 |
| 7 the next Heart's prep seat | **open** | she loses it again when she arrives early: R10 |
| 8 the swap out of the world | closed | the repairer's choice holds; the chained swap is WP-30's |
| 9 the shift's budget | **open** | the budget holds, the waiting list does not: R9 |
| 10 a lure's bait and coins | closed | a13; one edge: R13 |
| 11 junk in the Heart's entry | closed | one level deeper: R11 |
| 12 the merge with econz | closed | test_hollow_econz rc 0 on the merged tree |
| 13 mission_home | closed here | handed to WP-23 |
| 14 heart_ok fails open | closed | one reading left: R11 |
| 15 the cost of a decision (A12) | closed | 0.90 to 0.98 of the cost before the repair |

## What is wrong now

### R1. A spent woman is never led off the wheel or a loom (bug)

*New; in the build, missed by the first verdict.*

A woman worn out at the wheel or a loom is never led off. Her exit 'spent' (strain 0.6 or energy under 0.12) comes due at every decision, but the only place on its list is the Somnarium, which is not live yet. The promised last resort adds nothing: alloc._with_rest (alloc.py:1976) appends only plan.rest_for(kind), and with the live kinds that list is empty, because the berth counts as distressing. The end of her shift does not help: the exit rule matches before the 'done' branch that would send her to a berth. The real Heart's 'relieved' and the Echo Crown's 'voice kept' can end the same way. Once every kind is live it returns whenever the Shelfward and the Somnarium are full.

**Evidence.** a39, nothing pinned: five rested women (strain 0.2) start a shift at the wheel and two looms, nobody near, 8 berths free. On the branch none is ever taken off: after 14 gh strain is 1.0 at the wheel and 0.78 at the looms, after 48 gh it is 1.0 for all five, 39 to 42 gh past the mark. The code before the repair does the same; the v1 Cantor moved four of the five within 12 gh. a37, strain 0.65 or energy 0.1 held, 12 to 16 berths and both cradles free: no move in 24 decisions over 14 gh, watched or not; the same for an exhausted woman in the real Heart (wip/d1-inmost). a38, the 47-kind model with Shelfward and Somnarium full: 28 of 34 working kinds keep a woman whose session is over, beside free berths. The suite tests rest_for on the model only, with free shelves.

**Fix.** In _with_rest and _done_to end every list with somewhere she can rest: the recovery kinds for what wore her out (economy_minds.md:1678: strain, energy: Somnarium, then cradle, then niche), then rest_for(kind), then plan.holding, never her own kind. Tried on the branch with rest_for + holding (rv2/sketch5_N_on_branch.diff): all five reach a berth (at 10.4 and 12.4 gh), no dead end is left on the live kinds or the model, and test_hollow_cantor2 shows only its three clock reds. Add two checks: a spent woman in a hive of live kinds only, and a finished session with every niche and labour bed full.

### R2. A full hive keeps women past their exits, also after the player's sabotage (audit F1(2)) (boundary)

*New; audit F1(2); reported by the integration package in runs/wp22/from_integ.md; in the build, missed by the first verdict.*

When every place of rest is taken, a due exit is dropped and she stays in her device; a pen is never offered. After the player's own sabotage this keeps women at work longer than in the untouched twin, which F1(2) forbids: under the tag nobody leaves a berth, so no place ever comes free. It needs no player either: in a full hive women stay in the frame for good. alloc._best_dest (alloc.py:1996) returns None and nothing takes over, although _with_rest promises that nobody is left past her exit and target H8 allows no drained woman to wait over 24 gh.

**Evidence.** a33, hivetwin's world, 12 of 12 berths and both cradles full, five pens empty: the player halts ONE frame. Over 24 gh the hours held rise, twin to lever, from 5 to 24 for three women, 7 to 24 for a fourth and 16 to 24 for a fifth; the Cantor posts nothing at all. a32, 6 gh: after any stop, jam or stale effect on any live kind somebody is worse, 64 of 64 on the branch; with berths free (8 women) nobody is held longer. a31, nobody's hand in it: four women stay in four frames for 144 of 144 gh, about 19 of them past plasma 0.55. The code before the repair does the same.

**Fix.** End such an exit in a pen on a lit deck: out of the world devices.release_record and pen_put_record, in it a Keeper's order to the pen, also while a tag stands (it adds no woman and no hour). Tried on the branch together with R1's fix (rv2/sketch3_M.diff): the longest stay in the full hive falls from 144 to 3.2 gh, and a32 from 64 to 5 of 64. Of those five, three are other women taken after the tag had ended (re-assignment, allowed) and two are the halted frame's own woman, one hour over the twin, because the Frame has no session end (WP-21b, runs/wp21b/from_integ.md). Add both cases as checks.

### R3. An unwatched hive never staffs its wheel or looms (bug)

*Finding 4's root, left in place for every kind but the Heart.*

A hive nobody watches never staffs its wheel or its looms: their entry rule reads body.energy, and a body.* or mind.* clause is False for a woman out of the world. The banks run dry and the decks go dark within three game days. The repair waived those clauses in heart_fit only; _Need.gate_mask (alloc.py:1680), _work_ok (1917) and _rested_for (2900) keep the old reading, and two checks pin it (tests/test_hollow_cantor2.py:324 and 1712). Design 9.5 wants the same rosters watched or not.

**Evidence.** a4, 18 women, three unwatched game days: with the v1 Cantor 47 h a day at the wheel, 61 h at the looms, banks 0.99 at 60 gh; with the v2 Cantor 0 h at both, banks 0.06, 0.15 and 0.49. a3, a26: both live labour kinds and 19 kinds of the model take a rested woman in the world and never out of it. WP-30 found the same on its own (runs/wp30/needs.md N2).

**Fix.** Already repaired on fp/kits by 2f68811 (in factory-next): take that commit, do not write a second one. Checked there: no kind is closed to an unwatched woman any more. It should ship together with R5: without that the wheel gets 19 h and the looms 15 h a day, and most of the women end up on the floor.

### R4. An empty loom, memory loom or echo reads as switched off (bug)

*New; in the build since cbfd958, missed by the first verdict.*

An empty Labor Loom, Memory Loom or Echo Crown reads as switched off, so the Cantor never offers it to anyone. Their st['on'] means 'somebody is at work here now'; _devices_snap (cantor.py:934) and _dev_usable (904) take it for a switch. The suite hides it by switching the looms on by hand (tests/test_hollow_cantor2.py:3012-3014).

**Evidence.** a5, a freshly founded hive, a rested woman in the world, her fit as shipped and with the flag corrected: loom 0.0 and 0.25, memory 0.0 and 0.95, echo 0.0 and 0.95. The v1 Cantor's own test finds all three free. WP-30 found the same on its own (needs.md N1).

**Fix.** Already repaired on fp/kits by 7dcaa31 (economy.usable, in factory-next): take it. Checked there: all three read as places. One case is left: a frame the player once halted and that stands empty is usable at 0 of 30 decisions over 24 gh (a22), while v1 uses it again, because the Keeper who clamps the next woman in sets it going. Then let the test found its looms without the hand-set switch.

### R5. Unwatched, most women end up on the floor after their session (bug)

*New; not visible on fp/wp22 alone, live on the preview since fp/kits went in.*

In an unwatched hive most women end up set down on the floor when their session is over. The framework's bound (WP-21a, audit F3) acts 25 s after a session's end, the Cantor decides every 40 or 120 s and does not look ahead; and alloc.allocate serves finished sessions (prio 2) only after the needs (prio 1) have spent the movers. Nobody picks up a loose woman out of the world.

**Evidence.** a6 and a40 on fp/kits (2f68811), 18 women, three unwatched days: 14 are loose at the end at the 40 s cadence, 16 at 120 s. In all 30 cases no decision fell between the end of her session and the bound. R1's dead end plays no part: the count is the same with it closed. KITS measured 40 to 77 of 57 to 89 women after four days in larger hives (runs/kits/READY.md).

**Fix.** For a woman out of the world read a session that ends before the next decision (snap['dt']) as finished, and keep the movers of finished sessions before _needs spends them. Tried on fp/kits (rv2/sketch8_seam_on_kits.diff): the look-ahead alone leaves 3 and 10 set down, both together 3 and 4. The rest need the pick-up that KITS is testing now (background.fetch, not committed at 11:35 UTC); it brings women back but leaves both causes, so agree with KITS who does which half. Check: nobody loose after three unwatched days.

### R6. A full labour line stands empty for the next shift (bug)

*New; in the build, missed by the first verdict.*

A labour line whose seats are all taken at the shift change stands nearly empty for the whole next shift. alloc.rosters (alloc.py:2702) puts a woman on the coming roster and skips her when D.place finds no free seat: she is neither posted nor waiting, so nobody follows when the sleepers leave. _roster_pairs (2822) does the same and empties the coming roster. It reaches players with the first live Somnarium.

**Evidence.** a15, a galley with 8 of 8 seats taken: 8 to sleep, 0 to work, 0 waiting, 4 left on the roster; 65 woman-hours in 24 gh against 94 from an empty line, 5 against 30 in the first shift. a16: two looms alternate full and nearly empty shifts, 79 of 144 hours. a19: full Yoke beams post only the sleepers, the shift's roster is empty. The same on fp/kits.

**Fix.** Put a 'to work' move without a free seat into the waiting list (or promise her the sleeper's seat), let _shift_wait post it in the world too, and keep the pair roster. Tried in a scratch copy (rv2/sketch1_A_I_J_L.diff): looms 133 of 144 h, the galley its 96 target hours. Add a full line to the roster checks: no test gives one.

### R7. Regression: a failing woman's wrong order is kept (bug)

*Regression of 5e301a7.*

A failing woman whose standing prio-3 order does not lead to recovery is not re-ordered: alloc._exit_list (alloc.py:1945-1947) skips her as soon as any prio-3 move stands, and cantor.ask_v2 (cantor.py:1857) renews that order. Before the repair she was sent to a cradle.

**Evidence.** a1, an order to the Heart standing when her body fails (blood): before the repair a cradle, now still the Heart 3.6 gh later; a dark deck's order to a berth is kept too. a1d, her own order to a cradle that then breaks, fills or is switched off: before the repair another cradle, now the dead one, 3 of 3. a17, a prompt Keeper: she is led to the Heart, refused as failing, then taken to a cradle, 0.6 gh later; out of the world it takes 4.2 gh. A wrong trip and a delay, no lasting harm: the hard mark still acts. The same on fp/kits.

**Fix.** Keep a standing prio-3 move only when it goes to a usable recovery place with a seat free or reserved for her; otherwise replace it, in _exit_list and in ask_v2. Tried in a scratch copy (rv2/sketch1_A_I_J_L.diff; it lacks the seat test, so the filled cradle stays wrong there). Add the cases: an order to a working kind, a dark deck's order to a berth, a cradle that breaks, fills or is switched off.

### R8. Regression: the player's cut of the Heart's woman does not stop the heart (bug)

*Regression of finding 5's repair.*

When the player cuts down the Heart's woman while an order of the Cantor's stands for her, the heart does not stop. _carry_out (cantor.py:1804) sets 'released' when the order is POSTED, and _hearts_seen (1977-2007) then reads any leaving as arranged; so does the real Heart's on_free. The flag stays up for the whole wait for a Keeper.

**Evidence.** a36 on the real Heart (wip/d1-inmost 2ae9d3a, with R1's fix: without it her exit never posts an order). Order standing, then the player, a rescuer or a power cut: the device shows 'handover', no stumble, alarm 0.10. No order standing, the player's cut: 'stop', the hive stumbles, alarm 0.40. a30 shows the missing stop on the branch and fp/kits; before the repair all these leavings were stops. controls.md:1704 promises for the cut: the heart stops, every unit freezes a few seconds, the hive stumbles for a game hour.

**Fix.** Keep 'an order is posted' apart from 'she was led away': a handover is only her leaving by the Keeper's fetch (devices.release 'transfer', then a lead or another place in the index) or a landing that calls heart_released; any other hand is a stop. Tell the Heart's builder (WP-D1.1) what on_free may read. Tried in a scratch copy (rv2/sketch1_A_I_J_L.diff): only the Keeper's fetch is no stop. The suite's four cases empty the slot by hand; let them use the real fetch and the player's real release.

### R9. The shift's waiting list goes before the exits and is lost at the next change (bug)

*Finding 9 is only half closed.*

The shift's moves keep to the budget now, but the waiting list is served before the exits, is dropped at the next shift change, and is posted without looking at the woman again.

**Evidence.** a2, remote, 22 women on three lines and three drained women in frames, at the preview's 120 s cadence: four women are led off a decision, the last at 9.6 gh; five entries are dropped at the change and those five women set down loose; the three drained women get no move in 24 gh. At the branch's 40 s the last goes at 3.2 gh and the drained wait 2.4 gh behind the queue. a7: a waiting woman drained to plasma 0.7 is still sent to the galley; a Yoke pair is split (budget of one: one goes, one waits; one seat free on each of two beams: one to each).

**Fix.** Serve the exits before the waiting list (_shift_wait, cantor.py:1692); keep 'to sleep' entries across shifts until they are done; check gate, bars and tags again when posting; post a pair together and to one device.

### R10. The next Heart loses her prep seat when she arrives early (bug)

*Finding 7's repair does not last.*

The next Heart now gets her prep seat at the Consoler, but when she arrives early her own 'calmer' exit takes her to a Shelfward niche at the next decision, and she is fetched to the Heart from there. Design economy_minds.md:903 says: her next device (order.after).

**Evidence.** a14, in the world, a calm woman (fear 0.15), the model's Consoler row, a Shelfward in the hive: with a walk of 5 or 20 s all 5 prep seats were left for the Shelfward, with 35 s none, with 60 s one. The same on fp/kits. Without a Shelfward, or out of the world, she stays.

**Fix.** While she is the Heart's 'next' and sits at her prep seat, hold back her own calmer and done exits (up to the 2 gh cap); the floor's ask still moves her. Tried in a scratch copy (rv2/sketch1_A_I_J_L.diff): no seat left early at 5, 20, 35 or 60 s.

### R11. Junk in a save, one level deeper (minor)

*Findings 11 and 14, one level deeper.*

Three more junk values in a save stop the Cantor or hide a woman from it, and a junk confidence counts as full trust.

**Evidence.** a8: 12 of 475 single junk values still do harm, the same as before the repair. eco['shift']['roster'] not a dict: every allocation of that hive fails. cs['mv'][nid][1] unhashable: the Cantor no longer sees that woman. cs['after'][nid]['dev'] unhashable: _plan_after fails at every decision. a29: a confidence c of None, a word, a list, a dict, a bool, NaN or infinity reads as 1.0 (alloc.py:1339), so she is planned as the Heart, while an honest 0.3 is refused.

**Fix.** Clean the three in _cs and _shift as the Heart's entry is cleaned; read a confidence that is present but not a finite number as unknown.

### R12. A due exit without a mover is forgotten (minor)

*New.*

A due exit that finds no mover is forgotten: no record of it is kept, so a woman whose value drifts back under the mark before the next decision stays on.

**Evidence.** a10c, the preview before fp/kits, remote: w2's 'drained' exit at 21.6 gh lost the budget of two to w15 and w16; by 24.0 gh her plasma was just under 0.55, and she stayed in the frame past 62 gh. At the branch's own cadence the longest stay is 8.8 gh.

**Fix.** Remember a due exit until she has been moved, and serve exits of equal priority by how long they have been due.

### R13. A lure leaves although its unit is dead (minor)

*An edge of finding 10.*

A waiting lure whose unit has died still leaves when a dose arrives: the log says the dead unit was sent out, the dose is spent, and the bait and coins are lost.

**Evidence.** a13, case 2, on the branch and fp/kits: after the dose the mission is gone, and the bait ring and 3 of 20 coins with it. With no dose for a day (case 1) both come back.

**Fix.** In the waiting loop of _missions_v2 (cantor.py:2371) check that the unit is alive; if not, _bait_back(..., coins=True) and drop the mission.

### R14. Eight guards no check holds (minor)

Eight guards of the repair are held by no check: with any one of them taken out the suite stays green. The code itself is right.

**Evidence.** rv2/mut_rv2.py, 17 mutants: 6 caught, 11 survive, 3 of them harmless. The eight: the draw's day record, ask_v2 keeping a Keeper's claim, the waiting list's end at the shift, its wait for a free place, its skip of a woman with a move standing, the rosters keeping standing moves (to sleep and to work), and dt = 0.

**Fix.** Run the D6 chain through decide_v2 and add a check for each of the others.

## What I checked and found right

- Commits: the 12 commits 380301b..da99dbb are signed, carry the attribution lines, touch only the package's three files and no .pyc; owncheck is clean and the branch merges with factory without a conflict. The repair changed 17 functions, all of the v2 Cantor, none of the v1 Cantor.
- Finding 1 (F1(6)): fixed. 500 random hives, wounds never raise the need for ichor (a9); the code before the repair fails the same run.
- Finding 2 (D6): fixed on the Cantor's side. A woman is next drawn from 24.3 gh later and the record outlives her moves (a21). The device's own stamp med.draw_t is routed to WP-21b and still open there.
- Finding 3: fixed. A booking defers an exit and no longer drops it.
- Finding 6: fixed. The roll follows the time: 0.072 at 10 s, 0.165 at 30 s, 0.207 at 40 s, 0.492 at 120 s, 0 for no or negative time (a18).
- Finding 8, not fully repaired by the repairer's choice: the choice holds. The Heart stands empty 7 % of the time at 40 s and 15 % at 120 s, with no heart stop (a12); the chained swap is WP-30's item 10.
- Finding 10: fixed. Bait and coins come back (a13), save for R13.
- Findings 11 and 14: fixed as reported; one level deeper is R11.
- Findings 12, 13 and 15: the econz merge works; mission_home is handed to WP-23 in the report its notes tell it to read; a decision costs 0.90 to 0.98 of what it did before the repair, 2.23 to 2.63 ms on a calm machine (limit 3.0).
- Closed only in part: finding 4 (right for the Heart, a12; its root is R3), 5 (the four false stops are gone; R8), 7 (R10) and 9 (R9).
- F1(2), its other half: no woman was added to a working device while a tag stood, in 540 tagged decisions over three seeds (a35).
- Save and reload: identical runs with reloads at 8 remote and 6 far points and after every fifth beat (a27); a half-posted shift survives a reload with the same times (a28).
- Tests: the changes read in full, no check was weakened.
- Content: the 2379 added lines and doc_delta.md hold nothing forbidden and no model names. A pregnant woman is kept out of the raids' and lures' pick by fp/nopreg, which merges without a conflict.

## Tests

| run | result |
|---|---|
| test_hollow.py (branch, heavy) | rc 0, 544 s |
| test_hollow_holds.py (branch, heavy) | rc 0, 318 s, 52 ok |
| test_hollow_words.py, test_hollow_logistics.py (branch) | rc 0 |
| test_hollow_cantor2.py (branch, timed, load 31) | rc 1, clock only: A12 4.943 and 4.591 ms (limit 3.0), pure sections 13.98 s |
| test_hollow_registry.py (branch, timed) | rc 1, clock only: R-11 6.31 s, suite 12.56 s. Base: the same two, 8.33 and 15.76 s |
| test_hollow_economy.py (branch, timed) | rc 1, clock only: 13.38 s. Base: the same one, 15.36 s |
| test_hollow_background.py (timed) | branch: rc 1, clock only. Merged with factory: rc 1, 4 clock reds, near 3.37 / 10.51 ms and far 9.71 / 13.85 ms among them. Base: rc 1, 2 clock reds, near and far pass |
| factory + fp/wp22 merged: words, econz, cantor2, registry, economy, logistics | words and econz rc 0; the others rc 1, clock only. Logistics fails its 3 s limit on the base too, 3 of 3 runs |
| test_hollow_cantor2.py on the branch with R1's fix sketched (light, busy machine) | rc 1, the three clock reds only |
| the first verifier's probes (runs/wp22/verify) on da99dbb | 23 ok, 7 BAD, all 7 accepted or superseded (see notes) |
| the repairer's proofs x_reissue, x_d6, x_p8 | ok; mutate2.py not rerun |
| my mutants (runs/wp22/rv2/mut_rv2.py) | 6 of 17 caught (R14) |
| my probes a1 to a40 (runs/wp22/rv2, logs in rv2/logs) | the figures in the findings and in checked_ok |

## Notes

- Cost: with the v2 Cantor a background beat takes 18 to 26 % longer than on the base (four interleaved rounds). On a calm machine it stays inside the limits, the near beat with little room.
- The first verifier's 7 BAD: P7b waits for WP-21b; P8 reads too early (x_p8 is ok); P9 and P21 are WP-30's; P12 (exit) is superseded by P13; P15 is an accepted deviation; P20 calls alloc without dt.
- No change needed in this package: the order reason 'failing:blood' is missing from alien_mind.ORDER_FIRST (WP-23); with the clock set back dt is 0 for one decision, harmless.
- Not done: mutate2.py was not rerun; a8 on fp/kits did not finish in its 300 s; no browser run, the package has no client code.
- All clock figures were taken under load.
- My mistake: most of my own probes ran outside hrun, about 130 commands between 08:52 and 11:35 UTC, 33 of them over 30 s (55 minutes together), plus a mutant and an evidence batch in the background, most of it at low priority. The suites on the real trees went through hrun, but for the logistics comparison. Another package's clock check that went red in that time deserves a rerun.
- The sketches test the advice; they are not patches to merge.

## Where everything is

- Probes, logs and sketch diffs: `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp22/rv2/` (logs in `logs/`, one per probe and tree).
- Suite logs: `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp22-rv2/logs/`.
- Scratch trees with the sketches applied: `/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp22/rv2/` (`sketch6` = the branch with R1's and R2's fixes, `sketch8` = `fp/kits` with R1's and R5's).
- The same content as data: `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp22/reverdict.json`.
