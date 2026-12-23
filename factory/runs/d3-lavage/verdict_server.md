# WP-D3.5 lavage, server and mind: FAIL

Server and mind only. No boundary finding. The dump_kindspec gap should go to the coordinator. While the vapour is vented the floor still runs at 0.5 m/s but the hive books no torque for it (probe3 L: 0.0 in 30 s), because the 'stop' effect marks the machine stopped; the builder lists the running floor as a deviation, not the unbooked torque. I shared the hrun name d3-lavage-v with the other verifier, so its log folder holds both our runs. Both scratch worktrees are removed; nothing was committed to the branch.

## Findings
1. **bug** Women who join an empty lane at different times inside one unworked beat, out of the world, are treated as having come in together: a later one is marked out before she can have walked it, her session is cut short and she is credited a whole pass.
   - Evidence: verify/probe3.py G: four put by put_record at +5, +10, +40, +45 s, then one beat. Session ends fall from 53.4/58.4/86.4/91.4 to 46.2/50.3/52.3/56.4, so the last two walk the 20 m lane in about 12 s. verify/probe2.py A: one step differs from 1 s steps in out time by 11.5 s (seed 9, short) or in whether she is out at all. Cause: dev_lavage._sync uses late = (at - pr['t']) * pr['v'], and pr['v'] is 0 while the lane was empty. manager.py:962 and :1280 (arrivals) call put_record directly, without background.work_to first; I read that path, I did not run it. U8 does not cover staggered joins.
   - Fix: In advance(), split the step at each join time: move the floor to the join, add her, go on (same pace, will and vapour as the step). Add a check to tests/kinds/lavage.py: random staggered joins, one step against 1 s steps, both variants.
2. **bug** A pass walked out of the world is lost if the player stays away more than 72 game hours (3600 clock s), or if more than 64 women are owed. The same life is then different near and far, and until it is paid her record says she is unwashed.
   - Evidence: verify/probe.py C: hygiene 0.30, full pass far, released. Seen 2 game days later: 0.30 -> 0.85. Seen 4 game days later: 0.30 -> 0.30, debt dropped. Code: _settle, OWE_H = 72, OWE_MAX = 64. The page states the limit, but plan 2.0 and LESSONS 4 ask for the same life near and far.
   - Fix: Write it to her record through the background I/O queue (background.io, which exists for this), or keep the debt until it is paid or she is dead or gone. Test an absence longer than 3 game days.
3. **bug** The exit 'washed' (to the Carousel or the Shelf Ward) never holds for a woman out of the world, so in an unwatched hive a finished walker leaves by the plain 'done' path, whose destinations are rest kinds only.
   - Evidence: verify/probe2.py D: near, out=True, rule True; far, out=True, rule False. The row's rule is ['ah.done','is',True], and ah.* is missing out of the world (LESSONS 26). alloc._exit_list then falls through to _done_to (read, not run through a full allocation).
   - Fix: Decide the exit by something the Cantor sees in both worlds, for example cantor.note when she steps off plus a notes.* clause in the rule. Test the rule near and far.
4. **bug** With the vapour vented, her mind and words still say she was treated: she reports the metallic vapour, feels it, says she is clean, and gets the lasting memory that she 'came out clean and dry'.
   - Evidence: verify/probe4.py: vented, hygiene ends at 0.29. body_text at 6 s: 'A warm dry breath comes out of the ribs beside you; it tastes of metal...'; said: 'Clean. My own coat, my own boots...'; memory: 'I was walked under eight arches of black bone and came out clean and dry'. tick sets ah['in'] from the arch alone; body_text and feel never read breath(); 'out' is sent whatever w['q'] is. Coordinator's rule: words follow the machine.
   - Fix: Gate ah['in'], feel and body_text on breath(); send a different event (own lines, thought and memory) when she steps off with little or none of the vapour had.
5. **minor** Her body text says the floor slides under her shoes when it stands.
   - Evidence: verify/probe4.py: 3 s after halt, body_text = 'The floor slides under your shoes and the loop keeps your right hand a little ahead of you.' From the code the same fallback serves jam, on foot and waiting beside the entry.
   - Fix: Branch body_text on the floor's state: waiting, standing, on foot, moving.
6. **minor** On the short lane (large hives, 4 arches, 3 + 1) her memory and persona say eight arches, five of vapour and three warm.
   - Evidence: verify/probe4.py, var short: memory 'I was walked under eight arches of black bone...'. PERSONA and the row's 'out' memory are fixed text; ARCHES['short'] has 4 pillars.
   - Fix: Word both without a number, or by variant; the counting lines too.
7. **minor** The dial 'Vapour warmth' changes only its own gauge: nothing about her, the arches, the words or the tile follows it.
   - Evidence: verify/probe2.py E: vap to 38 changes vals.vap_c and no tile state; breath() stays (1.0, 0.6). dev_lavage reads the dial only in _floor's vap_c. The air dial does change st.ht and the arches.
   - Fix: Give it a visible or felt effect inside the care class, for example the warmth about her and the vapour's small discomfort.
8. **minor** When the floor is slower than 0.5 m/s, passes on the long lane end by the clock before she steps off, so she is never 'done': no out event, no pass log, no 'washed' exit even in the world.
   - Evidence: verify/probe.py B, long lane at session end: one constant stopper: all four at 17.5-18.5 m, done False; on foot (torque 0.1, the wave's stepmill scenario): all four at 14.7-17.1 m, done False; hygiene is still +0.55. On foot also fails on the short lane. session_s always uses PACE + 8 s. The page says she steps aside past the last arch and is let go.
   - Fix: Compute session_s at put time from the pace the floor has then (cap_h must allow about 1.7 h on foot), and count the pass complete once she is past the last arch; or say on the page what happens.
9. **minor** The page and the module docstring promise what no rule does: that a vented walker 'will have to walk it again' and that anyone under hygiene 0.35 is sent back.
   - Evidence: docs/hollow-kinds/lavage.md (intro, 'What it does for her', the vent row) and dev_lavage's docstring, against the builder's own needs.md 6. In alloc.py lavage is named only in LIGHT and in the intake order, and the row makes nothing for the need vector to want.
   - Fix: Reword until the allocation rule exists, and keep needs.md 6.
10. **minor** Damaged saved proc data stops the machine from updating every beat; it does not repair itself.
   - Evidence: verify/probe3.py H: proc.owe = {'zz': None}, {'zz': ['a','b']} or [1] raises in _settle on every beat (70 errors in the run), so work() never reaches _publish; a w entry without 'o' raises KeyError in advance; d = NaN stays NaN while she is on it.
   - Fix: Validate owe and w entries when read (drop what is malformed) and reset a d that is not finite.
11. **minor** The unseen restart needs a Wright, although the chore is the Wright's or the Keeper's: a far hive with only a Keeper leaves a halted lane standing.
   - Evidence: verify/probe3.py K: halted 4 game hours unseen: restarted with a wright, still 'halt' with a keeper only. work() asks has_caste(H, hive, 'wright') for both jobs.
   - Fix: Ask for any caste of the chore's row (restart: wright or keeper).

## Checked and right
- Six commits read in full on the server side, all signed with the attribution lines; owncheck CLEAN, 7 files
- With everyone on the lane from the start: all four finish inside their sessions at 0.5 m/s on both variants, +0.55 hygiene, about 0.94 m apart at the least; U8's one-step check green
- The stop flag holds the floor 3 s in 15 for everyone; a woman who is down holds it; slack shaft: 0.35 m/s on foot
- No water drawn; words and lines suites green on the merged tree; I read every line, thought and label on the server side and found nothing sexual, reproductive or wet, and the only touch is the loop over the cuff
- Jam is refused while anyone is on the floor; free and catch are refused while it moves; the player cannot use restart or unjam; vent, halt and jam in every order are cleared by the hive's own chores
- Air dial capped at 0.89 = 40 C; the panel's one-way and session checks in the controls fuzz green on 3 seeds
- Under 18s and men are refused (G4)
- proc survives a JSON round trip mid-walk; saves and creative suites green

## Runs
- test_hollow_kind.py --kind lavage (scratch merge: factory-next 66dabc8 + wp31r + wp23 + wp28), 5 runs, 5 seeds: RED: 83 ok, 3 failed on the one read line by line; 3 failed on each of the other four. U4 'phrase' (the runner's gap, as the builder says) and G4 pregnant woman accepted by put and put_record; put does the same on cradle, so the framework here, not this kind
- test_hollow_kind.py --world: NOT RUN: the runner's parser on fp/wp31r 7f61f73 has no --world
- castes2, words, lines, holds, panel, econz, devices, standins, captive_mind --no-world (same scratch merge): PASS
- saves, creative (branch + factory-next): PASS
- test_hollow_registry.py (branch + factory-next 66dabc8): RED, 1; green on factory-next. tools/dump_kindspec.py dumps the rows without importing the device modules, so the verbs compiled from Controls are missing. Reads as a shared-tool gap for any live kind with a Controls table; not in needs.md
- test_hollow_chores.py, test_hollow_minds2.py: RED, 1 each; green on factory-next. They expect no service rows and no live factory kind, as the builder says
- test_hollow_safety.py: RED, 3; the same 3 on factory-next
- test_hollow_controls_fuzz.py --kinds lavage (default seed, 77, 9091): RED, 3 each, all S4: the twin world holds no lavage (2 lines) and ECO._fail is missing. I-CARE judged 0 verbs, so it is unproven for this kind
- test_hollow_floor2.py, test_hollow_balance.py: NOT RUN: the files are not in factory-next or the scratch merge
- cantor2, economy, background, framework2, factory_client, shaders, people: NOT RUN by me; the builder's results stand unchecked
- own probes: verify/probe.py, probe2.py, probe3.py, probe4.py: The findings above
