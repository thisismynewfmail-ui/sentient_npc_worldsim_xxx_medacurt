# WP-D5.2 consoler, server and mind: FAIL

## Findings
1. **bug** There is no catch_up: what the machine takes off her fear and stress while she is out of the world is lost for good, though its hush and ward call do go on. The harm-side effect accrues out of sight and the comfort, which is the whole purpose of the kind, does not.
   * Evidence: sentient/hollow/dev_consoler.py defines bg (on_med only) and no catch_up; the framework default copies med only. verify/probe1.py, same seed, one game hour: in the world fear 0.866 -> 0.512, stress -> 0.604, hush 0.0224; away and back: fear 0.866 -> 0.858, stress 0.778, hush 0.0196. The module header ('one rule serves tick, bg, exit_t and exposure') and the page ('the same rules run in one step') hide it; the page then says her fear is 'the record's own'. The definition of done lists catch_up.
   * Fix: Add catch_up(H, hive, dev, slot, n, ah, dtc, now): call super (copies med), then with h = dtc/GH take FEAR_H * comfort(dev, TURN_BG) * effort * h off fear (floor FEAR_FLOOR, never raising it) and STRESS_H * the same off stress. Share the rule with tick. Add an own check (an hour away = the machine's own hour near, with turn 0.2) and correct the page.
2. **bug** While the vital floor eases her (ah['ease']) the panel, the tile and the exposure state a procedure that is not running (LESSONS 58: Kind.vals must look at ah['ease']).
   * Evidence: verify/probe2.py, blood loss pinned at 0.375, ah['ease'] = 'blood': tick is no longer called and hush rises by 0.00000 in 10 s, but st.hand stays 1 and st.hum 0.55; vals says down 0.15, takes 1.0, hush_rate 0.02, 'It hums to her and keeps its hand over hers.', handword 'resting'; exposure still gives hush 0.02. Nothing in dev_consoler.py reads ah['ease'].
   * Fix: One helper for 'it acts on her now' (running and not eased), read by vals, _rate/exit_t, exposure, _word and work: rates, comfort and exposure 0, the hand lifted (Kind.ease or work sets st.hand 0), a word that says it has drawn back because she is failing. Add a check.
3. **bug** Tuning the reeds to her song is a care verb, but it leaves a sabotage record for the hive to find and to raise its alarm over.
   * Evidence: verify/probe4.py: after a successful song, dev['sab'] = {'song': {'by': 'p', 'lv': 0.03, 'fx': None, 'lk': ['reeds']}}. The Lock('reeds', 'align', ...) in the Controls table gives no found level, so the engine's default 0.03 applies. LESSONS 25 asks for found=0.0 on align locks, a care verb's lock too.
   * Fix: Lock('reeds', 'align', ..., found=0.0), and an own check that dev['sab'] has no 'song' afterwards.
4. **minor** One reed serves every voice: a reed grown for one woman's sister stays in the throat and then hums in another woman's sister's voice, with nothing drawn and even with an empty bank.
   * Evidence: _reed returns True as soon as tray['voices'] >= 1 and never asks whose reed it is; on_free clears proc.vo and leaves the reed. verify/probe1.py: the second woman (Bertha) has st.vc 1 with 0.0 drawn. verify/probe4.py: with bank voices 0.0 the panel says 'her sister Bertha's, kept by the Echo Cistern'.
   * Fix: Remember whose voice the reed is (proc.reed_of). For another voice return the reed to the bank and draw one, or, if the bank has none, hum plainly.
5. **minor** The panel's values pass is at or over its 0.3 ms limit, because the device verbs' predicates run the whole vals() again.
   * Evidence: verify/probe3.py, timed lane, processor time, median (machine loaded): machine 0.300 ms, tamper 0.287 ms, held 0.191 ms; vals() runs 4 times a pass on tamper and 3 on machine, 0.046 ms each. The builder's gate measured 0.325 and 0.401 ms and failed. LESSONS / handbook 02 pitfall 7 names the cause.
   * Fix: Let the predicates read the record directly (c.dev.get('broken'), proc_of(c.dev).get('plain'), ECO.running(c.dev), the tray) instead of c.v['plain'|'silent'|'run'|'reed'|'broken'], then re-time on a quiet machine.
6. **minor** The kind's page states things that are not so.
   * Evidence: docs/hollow-kinds/consoler.md: 'Say something through it (five phrases)' - the verb takes four (help, hold, name, look: ArgSpec.keys in the Controls table), as CONTROLS 4.1.8 has it; 'seven draws near' - the device kit measures 5 (7 is the budget). 'It never touches her' is said without the other half: in mode lean she leans on it ('leaning on it, eyes half shut', 'Just the shoulder').
   * Fix: Write four phrases and name them, five draws, and that she may lean on it by her own choice while it never touches her.

## Tests
* test_hollow_kind --kind consoler (runner fp/wp31r), seeds 90211, 4711, 31337: 127 ok, 2 failed (U2 med.calls, U4 phrase), 4 skipped on each
* same, my own patch of the runner, seed 6061: U4 passes; U2 still failed: my patch did not reach the function U2 measures with. My probes show med.calls['ward'] rising as the row says
* registry, panel --kind, lines, words, captive_mind --no-world: ok
* test_hollow_saves, test_hollow_creative: ok here and on factory-next
* test_hollow_controls_fuzz --kinds consoler, FUZZ_SEED 90211: 5 failed, all in the suite's own scenes (F-8, I-PREFIX with 0 prefixes, S4: no consoler in its twin world and economy._fail missing); I-CARE did not judge this kind, my twins did in part
* test_hollow_minds2: 1 failed ('no factory kind is live yet'); ok on factory-next; the suite's assumption, true of any live kind
* test_hollow_cantor2: 3 time limits failed, the same 3 on factory-next
* test_hollow_economy: only its own time limit failed, on factory-next too
* test_hollow_castes2 --kind consoler --unit and U-C, with fp/wp23's files: ok (40 checks, 0 failed): the failure in needs.md B is gone
* test_hollow_floor2, test_hollow_kind --world: NOT RUN: the floor suite is not on factory-next or fp/wp28-b2; the runner's text names --world but it has no such option

## Checked and right
* all 11 commits signed; owncheck CLEAN, 7 files, no .pyc; both merges bring only shared suites
* rates: fear -0.15 (floor 0.2), stress -0.10, hush and ward call +0.02 a game hour; turn gives half the comfort, 0.3 of the hush
* 60 random runs of up to 4 player verbs each: no act moved her projected end later
* twins over 2 game hours, lit and dark deck: no verb raised hush or the call or held her longer; lift and silence leave more fear, as designed; plain and reed differ by under 0.01. pith was refused for want of an item, so its twin did not judge it
* junk arguments and undeclared verbs changed nothing; the dial turns down only
* 17.9-year-old refused in and out of the world; nine ways out leave the device clean
* one-day step out of the world: hush stops at her session's end and she is let go
* creative mode: collar and free leave no record and no alarm
* mid-session record survives a JSON round trip
* chores attune, clear, service open, refuse strangers and close; the dial goes back through the framework's service
* text read in full (row, lines, thoughts, persona, log, panel, page): nothing sexual or reproductive, nothing wet, no touch on her but the loose cuff over her sleeve

## Notes
Not this package's to fix: consoler:4 (hive2/spots.py, anchor (21,33) facing NORTH in cells x 21-22) has solid wall at her left where the figure is drawn; I confirmed it by reading, not by a picture. With the kind live that alcove shows the fault until spots.py changes (needs.md G). The DONE line for speak never shows: the framework answers every phrase with 'She hears you.' Probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d5-consoler/verify/probe1.py to probe4.py (they import a private export of the branch plus the runner, deleted since: set E to a new one); logs: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d5-consoler-v/logs/
