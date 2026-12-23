# WP-D1.3 galvanic: server and mind - FAIL

fp/d1-galvanic 299500c1 against factory-next 46b0af4.

## Findings

### 1. (bug)
A refusal cancels itself after one second. The woman who opens her cell is sent the string's own event word `drop`, whose row forces mode `watch` for 3 s. That takes her out of mode `open`, her will flag falls under 0.5 on that tick, the string closes and sends `run`; about 4 s later she opens again. So the kind's main act of will ('one woman who takes her palms off stops the string for all eight') is a one-second blink. She also says lines meant for the others about herself ('Whoever you are, I'd shake your hand if I could reach it.', 'Who did that?').

Evidence: dev_galvanic.py tick: `up = ln.on and ln.who is None ...`, then `ev.append('run' if up else 'drop')` for every slot, the opener's included; kspec row events.drop = ('watch', 3.0, ...). Probe verify/p_opener2.py (real minds, one angry woman, only her will counted, 8 seeds x 400 s): as built 374 refusals, every one exactly 1 s, 374 notes.open; control with `drop` kept from the refuser: 80 refusals, median 10 s, mean 10.7 s, 80 notes. verify/p_opener3.py shows it second by second (open 0.77 -> drop -> watch 0.46 -> run -> open, every 4 s). Every blink is a CANTOR.note(open), and alloc.py:208 multiplies String fit by 0.35 a count (max 2), so she is written off within seconds. tests/kinds/galvanic.py `refusal` misses it because it runs with mind=False and a pinned flag.

Fix: In tick, do not send `drop` to the opener (slot == ln.who); if wanted give her a word of her own that forces nothing or forces `open`. Add a check with mind=True and nothing pinned: a refusal lasts as long as her mode does, she never says a galvanic.drop line about her own refusal, and one spell gives one note.

### 2. (bug)
With this kind live nobody sits at the looms of a medium hive, and the wheel of the medium archive hive is staffed under half the time. The builder reported it (needs.md 20) and left it for a decision; it is a regression of going live, not in this package's files.

Evidence: tests/test_hollow_ground.py run by me on both trees. Looms: medium harvest 19 of 37 looks on factory-next, 0 with the String; medium archive 16 -> 0; small labor 34 -> 15. Wheel: medium archive 27 -> 14 (FAIL). 4 FAIL lines against 2. Red on both trees: only the harvest bank line; the archive bank line turns green with the String (0.27 -> 0.62). From reading alloc.shift_targets: galvanic asks for up to 8 cells a string from what the wheels leave over; that this is what starves the looms is the likely cause, not proven by a changed run.

Fix: Route to the allocator's owner before the merge: keep a floor for the loom (and the wheel) before the String's cells are filled, then re-run test_hollow_ground. If the coordinator accepts the merge first, record that decision.

### 3. (bug)
The energy the string costs is lost when a woman leaves it out of the world. bg adds her worked hours to proc.s[slot].away_h and only catch_up (she comes back into the world while still seated) pays it. on_free resets the seat to FRESH, so a transfer, a release or a rescue out of the world drops the debt, and the usual end of a shift is out of the world. Near and far lives differ (LESSON 95).

Evidence: verify/p_far.py, 8 game hours, start energy 0.95, ways freed / transfer / rescued: in the world her energy is 0.307 at release; out of the world away_h = 8.0 before release and the record's energy is still 0.95 after it. Strain agrees (0.48 both ways). The string's own share of the lost cost is 8 x 0.03 = 0.24; the rest is exertion the framework itself does not charge far away.

Fix: Carry the debt with her, not with the seat: for example keep the worked hours in her index med (sm['med']), which goes with her and into the record, and pay it at the next catch_up or entry in any device; or ask the framework for a record hook at release. Add a near-against-far release check to tests/kinds/galvanic.py.

### 4. (minor)
The row and the page say a running string uses water 0.1 a game hour, but having none changes nothing: the output only reads the salt. economy_minds.md line 177 lists the String among the processes that stop when the cisterns reach their reserve.

Evidence: verify/p_edges.py: dev.sat.water 0 -> power 0.600 of 0.600; dev.sat.salt 0 -> 0.420. salt_f() reads sat.salt alone and Line.factor never reads sat.water. Latent today: economy._water returns early until a kind that makes water is live (the Yoke is still a stub). The per-kind runner cannot show it.

Fix: Let the water's satisfaction act on the string in Line (stop it, or dry the cushions as the salt does), show it on the panel (`why`, the factors bars) and check it with sat.water = 0; or record the deviation in doc_delta.md with the reason.

### 5. (minor)
The restart chore stays open while it cannot be done: with charge under 0.2 `restart` returns False until the string has been dark for 6 game hours, but the row's `when` only asks for st.on == False. A Wright would be sent to it again and again for those hours.

Evidence: verify/p_edges.py restartloop: charge 0, open chores ['restart', 'service'], do('restart') -> False three times, chore still open. In fp/wp23's chores.do a False effect only refreshes the chore, with no pause that I found; not run together with wp23.

Fix: Publish in proc whether a restart can catch (charge >= 0.2 or seeded) and ask for it in the chore's `when`, so the chore opens when it can succeed.

### 6. (minor)
Going live turns lines red in six shared suites that are green or less red on factory-next. Each comes from an assumption in the suite, as the builder said, but until their owners change them the preview goes red on this merge.

Evidence: Branch / factory-next FAIL lines, my runs: chores 1/0, minds2 1/0, captive_mind --no-world 1/0, work_devices 8/0, economy 2/1, safety 4/3. The shared fuzz for galvanic: 6, five because its player carries no metal, one (S4, economy._fail missing) from the suite itself.

Fix: Coordinator: route needs.md 1, 2, 3, 5, 6, 15, 16 and 17 to the suites' owners and merge those fixes with or before this package.

## Checked, nothing found
- owncheck CLEAN (7 files); all 14 commits signed, with the attribution lines; no model names in the diff
- Shared controls fuzz with chitin plates in the player's pack (private copy, S4 skipped), seeds 911, 60606 and 31337, FUZZ_N=250: ALL OK - I-MS, I-RX, I-GUARD, I-PREFIX and I-OUT hold
- Own verb fuzz, 60 seeds x 60 steps, real minds in about half: no exposure component raised, no body worse by an act, strain within 0..0.7, the switch never closed by the player
- Junk hdev_* messages: 6,000, none reached a kind effect, no error reported; the one record change came with an hdev_cfg message
- Junk in proc, st, p and mx of the record: 11 cases, nothing raised, power and strain sane
- One long step = many short ones out of the world: 600 clock s in 1, 7, 60 and 600 steps, strain equal to 0.001 with shunts on the way
- In the world and out of it on the same string: strain agrees; energy is paid when she comes back while seated
- Creative mode: `open` hidden raises no alarm and leaves no sabotage record; in survival +0.05 (the other verbs were not tried hidden)
- Tap: refused with no lumen above the reserve, one cell and a quarter of the pile a time; broken: no power, strain falls
- Restart, brine and retune refuse the player; a Wright's service finds the bypass
- Content boundaries on the server side (row, lines, thoughts, persona, panel text, page): nothing sexual or reproductive, sleeves dry, arms and hands only, no player verb that starts harm
- Mind gate: 0 failures

## Suites

| suite | result |
|---|---|
| test_hollow_kind --kind galvanic (3 seeds) | FAIL, same as reported: 133 ok, 6 failed, 2 skipped each time. 4 U-E lines: salt, water and heat counted per seat where the design says per string, power with ungraded women. 2 U-C lines: water treated as a stock. I agree they are the runner's |
| registry, devices, panel, panel_math, panel_client, lines, saves, standins, words, econz, decks | pass (11 suites) |
| test_hollow.py (heavy) | pass, on the merged branch (301 s) |
| test_hollow_holds | 1 of 3 runs failed on the branch (sling distance behind a walking unit), 2 passed, base passed once; intermittent, no String code involved that I can see |
| test_hollow_ground | FAIL 4, base 2 (finding 2) |
| test_hollow_controls_fuzz --kinds galvanic (3 seeds) | FAIL 6 each time (5 no plate in the pack, 1 S4); with plates and S4 skipped: pass on 3 seeds |
| test_hollow_chores | FAIL 1, base 0 |
| test_hollow_minds2 | FAIL 1, base 0 |
| test_hollow_captive_mind --no-world | FAIL 1, base 0 |
| test_hollow_work_devices | FAIL 8, base 0 |
| test_hollow_economy | FAIL 2, base 1 |
| test_hollow_safety | FAIL 4, base 3 (the extra one: the refusal counter) |
| test_hollow_background | FAIL 11, base 11, the same lines |
| check_mind.py --kind galvanic | pass |

## Notes

For the coordinator, not counted as a finding: bridging one woman can raise the real draw on her neighbour, because the help she gave ends (22 of 115 `closec` acts in my fuzz, e.g. 0.912 -> 1.030 of a cell's draw). The exposure is the promise without any help, so the monitor sees no rise; LESSON 21 asks for exactly that form. Decide whether it satisfies boundary 6. Also open and not in this package's files: the Wright only watches at a restart because the hive's stand is out of reach (needs.md 10; not re-measured). Not run: the runner's --world mode (does not exist yet), the full captive_mind with a world, hive_gen and hive_gen2, cantor2, people, floor, castes, balance; client, pictures and shaders belong to the other verifier. My first junk-message probe used a wrong message type and proved nothing; the result above is from the corrected one. Probes and run lists: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/verify/ ; logs: runs/d1-galvanic-v and runs/d1-galvanic-v-base. My two worktrees are removed.
