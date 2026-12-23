# WP-D1.1 inmost: server and mind verdict: FAIL

FAIL: one boundary finding (the care dial), five bugs, six minor. The formulas, the gate, the stop itself, the panel guard and the content of the words hold up; what fails is mostly states the kind's own checks do not visit. I agree with the builder that these reds lie outside its files: U4 'phrase' (the event visibly acts on her), U-E lumen (scaled by flow, as the row documents), minds2, ECO._fail, the safety reds. The creative failure came more often on this branch than on the base (2 of 3 against 1 of 5); too few runs to rule out a difference. For the coordinator (a binding boundary, not this package's): in my tree of this branch + fp/wp31r + fp/wp23, Devices.put accepts a pregnant woman in every kind I tried (inmost, berth, frame; runner G4). Check it before that merge lands. Probes and scripts: runs/d1-inmost/verify/ (probe1-6.py, fuzz_shim.py, suites.sh, gates.sh); logs: runs/d1-inmost-v/logs and runs/d1-inmost-vbase/logs. They need tests/kinds from fp/wp31r. Browser and pictures were left to the client verifier.

## Findings

1. **boundary** The care dial `warm` does nothing, and its one coded effect on her mind could only add fear. Its tip promises the opposite: 'A little warmth eases her fear, and with it the beat.'
   - Evidence: verify/probe2.py: twin beds with and without the dial at 36.9, core temperature started at 36.2, 36.6 and 37.0: body temperature and the 8-point fear trace are identical to 4 decimals (she is already at 37.0, above the dial's cap; tick only warms her while temp < warm). feel() reads c.get('dev'), but captive_mind's context has no 'dev' key (dumped), so that branch never runs. If it did run: mind.approach never pushes a feeling down, and feel() asks for fear 0.15. verify/probe1.py P1b, feel() called directly with a dev: fear 0.00 -> 0.09 and 0.05 -> 0.105 in 300 calls at 36.9, unchanged at 36.6 and unchanged from 0.3 and 0.8. So supplying the missing key alone would turn a care control into one that frightens her.
   - Fix: dev_inmost.feel: get the device through H.devices.get(ah['dev']) and lower fear (and stress) by a small bounded rate while the dial is over 36.6; never approach('fear', ...). Settle what the dial does to a body that is already 37.0, or drop that part of the text. Add a twin check to tests/kinds/inmost.py: with the dial her fear falls faster and never rises.

2. **bug** If the player (or a rescuer, or the floor) takes her out after the Cantor's order for her is given but before a Keeper has fetched her, the device treats it as a handover: no stop, no stumble, no +0.30 alarm. The panel promises 'The heart stops with her', and ECONOMY 5.7 names the player's release, a rescue and the floor's hard mark as stops.
   - Evidence: on_free looks only at cs['heart'][dev]['released'] and ignores `how`. cantor.move_all sets that flag when the order is issued (cantor.py, the 'released' line after order()), so it stands for the Keeper's whole walk. verify/probe1.py P2, flag set as the Cantor sets it, then the real panel verb `cut`: alarm +0.35, stumble None, fx ['handover'], st ho 1 stop 0. Without the flag: alarm +0.65, stumble set, fx ['stop']. I set the flag by hand; my stand-in run of the full beat never reached an order.
   - Fix: In on_free take the handover branch only for the hive's own move (how == 'transfer', or the word the Cantor's/Keeper's move uses). For freed, rescued, floor, power, gone and the rest pop 'released' first and call heart_stop. Check each way out with the flag set.

3. **bug** While the vital floor eases her, the Heart goes on from her last reading: it shows a calm beat and pumps at that rate while she is terrified and failing. LESSONS 58 names this trap.
   - Evidence: verify/probe2.py P5: ah.ease='blood'; proc.her stays fear 0.2152, hr 72.7 for 20 s while her real fear is 0.85 and her heart rate 131, with alarm 0.7; tile bpm 72, fl 0.757. The kind defines no ease(), and tick (the only reader) is not called. The ledger's own flow formula leaves a failing woman out, but work() overwrites the line with the device's value.
   - Fix: Give the kind an ease() that still reads her pulse, fear and rest, and let wants(), eco_units() and vals() treat an eased woman as the design wants (idle flow, no cells, the panel saying so). Add a check with ease on.

4. **bug** The panel, her mode words and her lines say she is holding out against an alarm when there is none. `hold` is the commonest mode in a quiet hive; ECONOMY 7.2 (line 1500) allows it only when the alarm is heard.
   - Evidence: scores(): (0.55 if hear else 0.22) + ... . verify/probe3.py with the ambient record running, 8 women, 200 s each: at alarm 0.0 modes are hold 321, rest 240, listen 188, drift 51 of 800. verify/probe6.py at alarm 0.0: the note reads 'She is keeping her breath slow against the alarm.', and she says 'Somebody's running. Go on, whoever you are.' and 'You can shout all you like out there.' With the alarm on, mean hold rises only from 0.194 to 0.226.
   - Fix: Gate `hold` on the alarm she hears (score near 0 without it), or give the quiet case its own mode and words, and make vals()['holds'] and WORDS follow the alarm. Then tune so that the alarm clearly raises hold. REACH['hold'] already sets the alarm.

5. **bug** One long step does not equal many short ones, although the docstring and the page say so. Three timed events are judged only at the end of a step.
   - Evidence: verify/probe2.py P3, a new heart after a stop, 450 s out of the world: one step ends with halt still 1, flow 0.25, lumen +0.000, bpm 40; 1200 steps end with halt gone, flow 0.82, lumen +0.834, bpm 72. P4 keep, 550 s unseen: one step uses 0.2 gel and ends at unkept_h 0; 1200 steps use 0.4 gel and end at 0.99. P4 bled main with 100 s left, 300 s: lumen +0.615 in one step against +0.491. The runner's U8 stays green because it only runs the plain state.
   - Fix: Cut work() at the event times inside the step: halt_t + FOUND_S (with halt_t set to the time she came in, not the end of the first step), bled_until and the hold's end, and the keep visits (number of visits = whole periods in the step, the remainder kept, gel per visit). Add these three states to the kind's own checks at 1 against 1200 steps.

6. **bug** Definition of done 6 is red: the castes suite fails 4 checks on the `keep` chore. The builder reported the suite as not existing, but it is on fp/wp23.
   - Evidence: fp/d1-inmost + fp/wp31r + fp/wp23 merged in a scratch tree, tests/test_hollow_castes2.py --kind inmost --unit: FAIL keep 'done by a keeper (False)', 'its materials spent', 'closed when it is done', 'out of sight 1.0 game hours'. Same with FUZZ_SEED 1 and 77. Cause: the rules ask the private dev.proc.who, so the suite (which puts a woman in for a dev.occ clause) opens the chore on an empty Heart, where keep() refuses.
   - Fix: Proven in scratch (suite then rc=0, 0 fails): in kspec/inmost.py write ["dev.occ", ">=", 1] in place of ["dev.proc.who", "==", 1] in both chores, and in restart() test any(dev.get('occ') or ()) in place of pr.get('who').

7. **minor** The row's stop (energy < 0.3) stops nothing: past it the Heart goes on making cells. The handbook (03_economy.md 3 and its checklist) asks eco_units to leave out a woman at her stops, or the kind's file to say why not.
   - Evidence: verify/probe6.py: energy held at 0.2 for 4 game hours, the stop rule true: flow 0.515, lumen +0.278, eco_units 0.515.
   - Fix: Return 0 from eco_units at the stop and decide what flow does there (idle is the natural answer), or declare GOES_ON with the reason in tests/kinds/inmost.py.

8. **minor** live=True is set while definition-of-done gates are red or unread: 6 (castes2, above) is this package's own, and 9 (review.md) is unticked.
   - Evidence: Plan 2.0: 'only then live=True'. out/d1-inmost/final/review.md still has 52 empty boxes. The runner's U4 and U-E, the fuzz and minds2 reds are in the suites (see notes); floor2 and --world do not exist yet.
   - Fix: Set live back to False until the findings are repaired, castes2 is green and the pictures are ticked; then set it again.

9. **minor** Two sentences on the page are untrue.
   - Evidence: docs/hollow-kinds/inmost.md:63 says a bled main means 'no flow for 2 game hours'; the effect is line_zero:flow:2 = flow 0.2 (measured 0.20). Line 36 says flow 'stays at 0.25' through a handover; the line eases: 0.64 at 10 s, 0.45 at 30 s, 0.32 at 60 s (verify/probe1.py P8), and the kind's check reads cantor.heart_flow, not the line.
   - Fix: Write 'flow 0.2 at most for 2 game hours, or until a Wright mends it' and 'flow eases toward 0.25'. Check the line itself in the handover test.

10. **minor** The telemetry can name a false cause: a flutter while the main is bled is logged as 'The beat fluttered: a bled main', though a bled main has no effect on her fear.
   - Evidence: By reading: tick() picks `why` from st.bleed; nothing in the kind links the bleed to her fear.
   - Fix: Name only causes that act: the alarm or her own fear. Or make the bleed something she really feels.

11. **minor** A damaged saved record stops the Heart: a proc.her that is not a full dict makes work() and vals() raise on every call.
   - Evidence: verify/probe2.py P9: 16 crashes (TypeError, KeyError) for proc.her = 'x', a number, True, a list, {'fear': 1} or {'fear': 'a'} with someone in it, called on the hooks directly. The other ten proc keys took all the junk.
   - Fix: Read `her` through one helper that returns a clean dict of four numbers, or None.

12. **minor** The kind's check 'she faces the landing' cannot fail if she faces away from it.
   - Evidence: tests/kinds/inmost.py uses abs(cos*... + sin*...) > 0.99. The code is right today: verify/probe5.py, all four rotations, body 1.15 m from the axis on the landing's side, facing it.
   - Fix: Compare the signed direction (-sin yaw, -cos yaw) with the direction from the axis to the anchor.

## Checked and right
- All 17 commits signed, attribution lines right, owncheck CLEAN (7 files), branch up to date with factory-next d6a9bea
- Economy: lumen matches 0.125 x flow x rate in the kind's own check; no lumen lost or doubled between tray, bank and spill (runner U5)
- Stops without a standing order (panel, freed, rescued, dark, broken, floor, bound, freed out of the world) all call heart_stop once with the right fx; alarm +0.65 for a freed woman
- The full gate for a new heart; nobody put in at once; comfort fallback left to the economy; label 'Lift her out of the heart', 3 s hold
- 16 junk panel messages refused with nothing changed; restart, retune and keep refused to the player
- Creative mode: cock, closecock and cut raise no alarm and leave no sabotage record
- 8 body profiles x 3 seeds at 40x and 200x: nobody dead, blood loss never past 0.40, nothing put back by the guards
- Phrases reach her and lower her fear (breathe 0.50 -> 0.30); out of the world no record is read before the session's end (U9)
- Her place and facing right at all four rotations of the hive
- Content in the server files and words: clothed adult, only wrist cuffs that read a pulse, nothing reproductive or sexual, no death or lasting harm, no refused images, unit work at the console

## Runs
- test_hollow_registry.py: PASS
- test_hollow_panel.py --kind inmost: PASS
- test_hollow_kind.py --kind inmost (fp/wp31r merged in scratch), seeds 11, 7331, 90210: FAIL 2 of 125 each: U4 'phrase' (spy) and U-E lumen (fear not pinned); both judged the runner's, see notes
- test_hollow_kind.py with fp/wp23 merged too, seed 55: FAIL 3: the same two, and G4 (a pregnant woman is not refused by put). Berth and frame fail G4 the same way in the same tree: the framework's put, not this kind
- test_hollow_kind.py --world: NOT RUN: this runner has no --world option yet
- test_hollow_controls_fuzz.py --kinds inmost: FAIL 2: I-PREFIX on 0 prefixes, S4 calls ECO._fail; the S4 failure is the same on factory-next
- the same fuzz with a scratch shim for ECO._fail, seeds 3, 4242, 990017: 60 walks clean and I-CARE PASS each time; only I-PREFIX on 0 prefixes left. I-CARE judges body harm and did not see the inert dial
- test_hollow_minds2.py --no-world: FAIL 1: pins that no factory kind is live; PASS on factory-next
- test_hollow_cantor2.py: FAIL once under load (4.42 s against 3 s), PASS on the timed lane
- test_hollow_castes2.py --kind inmost --unit (fp/wp23 merged in scratch), seeds 1 and 77: FAIL 4 each, all `keep`; 0 with the proposed fix
- test_hollow_lines.py, test_hollow_words.py, test_hollow_captive_mind.py --no-world, test_hollow_chores.py, test_hollow_saves.py, test_hollow_economy.py: PASS
- test_hollow_safety.py: FAIL 3; the same 3 on factory-next
- test_hollow_creative.py: 2 of 3 runs FAIL 'back in survival the Hollow go for the player again'; 1 of 5 on factory-next: intermittent before this package
- test_hollow_floor2.py: NOT RUN: not on factory-next, fp/wp28 or fp/wp28-b2
