# Verdict (server and mind): FAIL

Verified at bfe80bb against base d6a9bea. My probes are in runs/d4-spinneret/verify/ and run on a tree of the branch merged with fp/wp31r. The first four findings matter most: they are cases where the machine acts on her, or says it does, when it should not. A gap that remains: the floor suite and the runner's world mode do not exist yet, so definition-of-done lines 2 and 4 are not proven for a live kind; my 80 fuzz runs stand in only partly. Pictures and the client are the other verifier's. Lines withdrawn without freeing her stay out until she leaves, with no chore for it; I left that as a design choice.

## Findings

1. **bug**: Out of the world, the circuit is not given back when her session ends: 200 ml of her blood stays in the lines and the machine goes on turning until she is moved or set down.
   - Evidence: probe1.py part 1: end +5 to +21 clock s: circuit 200, st.sp 1.0, eff 1.0. probe2.py part 1: eco_units still 0.96 ten seconds past the end (ichor is charged for silk nobody winds), and with a move under way she still stands there at +70 s with 200 ml out. bg is cut at end_t by the framework and dev_spinneret.py session_done only notes 'best'. The module text and the page promise the blood back within 15 s of any stop, 'when her session is over' included. Handbook 01 checklist: ease and session_done call give_back; eco_units leaves out sdone.
   - Fix: In session_done call self.give_back(H, hive, dev, slot, nid, n), set the place's hold to 'ease' and eff to 0, and refresh the tile. This makes eco_units and work() read 0 too. ease must keep giving back, because one more tick follows session_done in the world. Add a far check past end_t to tests/kinds/spinneret.py.

2. **bug**: With no ichor the machine still takes her platelets at the full rate and makes nothing.
   - Evidence: probe1.py part 3, ichor 0 for an hour: sat.ichor 0, plt 0.080, 120 ml spun, silk 0.0; the panel says 'It spins 120 ml of her an hour' and '76 a minute'. probe3.py part 1: at sat 0.6 the draw is still full while the silk falls. pull() is clamp x power only. economy_minds.md line 202: when ichor is short 'Spinneret and Bloom wait'. The Orrery's rate already multiplies by sat.
   - Fix: Scale the draw (pull/course), exposure and the panel's figures by the satisfaction of ichor, and at 0 hold still with a WHY word ('the gland is dry'), circuit returned. Do not count sat twice in _wind, and do not let eco_units fall to 0 because sat is 0, or it cannot start again. Add a check.

3. **bug**: A failing woman who was eased in the world is drawn on again as soon as she is out of the world.
   - Evidence: probe2.py part 2 (flag set by hand with mark_failing): eased at plt 0.112, sm.failing set; after 50 far seconds plt 0.192, hold None, 1.57 bobbins in the tray. bg calls _hold, which clears 'ease', and never reads sm['failing']. eco_units leaves failing women out, so the ledger charges no ichor for that silk.
   - Fix: In bg: if sm.get('failing'), keep hold 'ease', draw nothing and return the circuit. Add a check. The framework has no guard here, so the coordinator may want the same look at the other draw kinds.

4. **bug**: The panel's 'load on her' gauge reads 1.0 (at the limit) while nothing is drawn.
   - Evidence: probe1.py part 6: at the platelet floor, with an open wound, and with the lines withdrawn, toll.v = 1.0 while the note beside it says 'It stands still' and pace is 0. The toll's braked flag is only not running / sealed / snarled. controls.md 4.2.2 defines the load as draw rate / the hive's rate.
   - Fix: Give the toll its own source, e.g. toll={'braked': 'fn:idle'} with idle = (why is not None), and leave fn:braked for the verbs. Add a check at the floor.

5. **bug**: A woman put in out of the world gets a false 'bobbin' event and memory when she comes into the world.
   - Evidence: probe1.py part 4: machine with 12.4 bobbins wound by others; she arrives far, comes in, and 20 s later 'bobbin' fires (t 5030) before any bobbin was finished with her there; the true one comes at 5050. on_enter never runs for her, so ah has no bob_n and tick reads 0.
   - Fix: In tick, if 'bob_n' is not in ah, set it to the present count of wound bobbins before comparing.

6. **minor**: The closed form is not closed for a woman with some blood loss: one long step differs from many short ones.
   - Evidence: probe1.py part 7, 150 s: loss 0.08 gives circuit 40 ml in one step, 200 ml in many (clock 0.03 against 0.07); loss 0.12 gives plt 0 and no silk against 0.076 and 0.61. The hold and the lending ceiling are judged once per step, without the blood she makes back. The page says an hour in one step and in 1200 agree; the tests use only a rested woman and one held throughout.
   - Fix: Work out in bg when REGEN brings her under LOSS_AGAIN and split the step there, and let the ceiling follow the regrowth. Test at 0.05, 0.08 and 0.12.

7. **minor**: The chill never comes on a rinse or a stop, the moment the blood runs back.
   - Evidence: probe1.py part 5: 200 ml given back after the brake, only 'still' fires. The branch asks for more than 20 ml in one tick, but the return is 13.3 ml a second, so at normal speed it is never met. During the draw it does fire.
   - Fix: Add up what came back since the stop, or fire once when a return begins; keep both floors.

8. **minor**: Lowered spars stay lowered after she is freed, and for the next woman if she is put in out of the world.
   - Evidence: probe2.py part 8: st.rest True on the empty machine and for the next far occupant. Only on_enter resets it, and it does not run out of the world, although its comment says the hive sets the spars for each woman.
   - Fix: Reset st['rest'] in on_free.

9. **minor**: The kind's page leaves out sections plan 2.0 requires.
   - Evidence: docs/hollow-kinds/spinneret.md has no session length (4 game hours, 0.5 least), no exits or entry rules, no item name (clot_silk), no fx or sounds (hollow_bobbin), no words keys, and lists the modes only in prose.
   - Fix: Add them from the row.

10. **minor**: Two texts contradict each other about her sleeves, and one suggests her clothing was opened.
   - Evidence: klines/spinneret.py DONE withdraw: 'Her sleeves fall closed.' THOUGHTS sight.spinneret: 'Her sleeves are still buttoned. She must have done that herself.' decisions.md boundary 2: 'No nudity, no undressing: the aliens never take clothing.' Nothing is taken here, but a sleeve that falls closed reads as one the machine had opened.
   - Fix: Reword both so the lines pass through the cloth, e.g. 'Two lines slide back into the board. Her arms are her own again.'

11. **minor**: test_hollow_creative.py gains a failure on this branch that the builder's report and needs.md do not mention.
   - Evidence: Branch: 1 failure, 'I-ALARM creative' (spinneret toggle: ok False, free ok False); base d6a9bea: 0. The test sends the first sabotage it finds with no argument and frees without a rinse, which this kind rightly refuses. verify/creative.py (creative mode switched on by replacing alarm.player_hidden) runs toggle, snarl, bobbin, the release and the override: all work, no alarm, no record.
   - Fix: Add it to needs.md for the test's owner: pick a device whose sabotage needs no argument, or send the lock's answer and run the release sequence. No change to the kind.

## Tests
- test_hollow_kind --kind spinneret (branch + fp/wp31r), seeds 101 202 303 404: pass, 0 failed each
- test_hollow_kind --world: not run: the runner on fp/wp31r has no --world option yet
- test_hollow_floor2: not run: the file is on no branch here (wp28 has not written it)
- test_hollow_castes2 (branch + fp/wp23): pass
- registry, panel, panel_math, econz, devices, words, lines, saves, holds, standins, tools, captive_mind --no-world: pass
- test_hollow_economy: 1 failure, the suite's own time limit (< 3 s); the base fails it too under the same load, also in the timed lane
- test_hollow_safety: 5 failures, 3 on the base. New: the lock's clue written at opening, and the dynamo's refusal count. With the REFUSED cap raised in a private copy the count check passes, so the builder's explanation of it holds. I did not re-prove the clue one
- test_hollow_chores: 2 failures, base 0: checks that take for granted that no job has a service row
- test_hollow_minds2: 1 failure, base 0: 'no factory kind is live yet'
- test_hollow_growth: 10 failures, base 9: new is 'a non-live kind is never grown'; one timing line differs each way
- test_hollow_framework2, test_hollow_logistics: 1 and 5 failures, the same lines on the base
- test_hollow_background: 11 failures, 12 on the base; none new
- test_hollow_creative: 1 failure, base 0: see the last finding
- test_hollow_controls_fuzz --kinds spinneret, seed 9191; whole suite, seed 5151: 2 failures (F-8, S4 _fail) and 1 (S4 _fail): the suite's known faults per LESSONS 43. The base was not run
- world_scene.py (the builder's scene), seeds 23 and 31: 31 passes: a woman drawn on and freed, no error. 23: no hive is founded, and the base fails the same way, so it says nothing about the kind
- verify/fuzz.py: 80 random runs, seeds 7 and 8181: no death, no error, circuit always 0..200 ml, no verb raised her exposure, nothing in GUARDED or MONOTONE
- owncheck; signatures: CLEAN, 7 files; all 10 commits signed

## Checked and right
- rates: 0.08 platelets, 0.667 bobbins, 13.3 ml ichor an hour; floor at 0.35
- the circuit returned on every way out the runner has, plus the override and a second give_back; leaving and coming back loses no blood
- seal, snarl and brake in every order: a chore opens, clears it, and only the sealed gland costs a bloom
- restart and unjam refuse the player, a captive and nobody; a 17.9-year-old and a man are refused a place
- junk in the saved record and junk panel messages: no exception; the clamp only goes down; the record survives a json round trip mid-draw
- a new machine has no chore open; exposure within 1 % of what a session then spins
- creative mode: every act works, no alarm and no record
- draw_t stamped, and draw_kinds() covers the kind by its med row
- no sexual or reproductive wording found in the row, the module, the words or the page; no verb starts or deepens harm
