import json
D="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-drover/"
f=lambda k,p,e,x:dict(kind=k,problem=p,evidence=e,fix=x)
v=dict(verdict="FAIL",findings=[
f("bug","The 'vmax' cap can be set from a boom that is standing still or still accelerating. The ring then crawls for the rest of the shift, or for every later shift that is put in out of the world. on_free (dev_drover.py, on_free) stores vmax = st.w * 4 whenever w > 0, including the decaying tail of a halt. Only on_enter and _start remove it, and on_enter never runs for a woman put in out of the world (LESSONS 50).",
 "verify/p1.py and p5.py. One woman leaving 1.0 / 2.0 / 2.9 s into a stumble's halt gives vmax 0.43 / 0.22 / 0.12 m/s, and the others gain 0.038 / 0.020 / 0.011 tone a game hour instead of 0.08. Through the framework's own beat: six sessions end one after another in the world (vmax left 0.00115), six women are put in out of the world, and after a full 4 game hours all six still have tone 0.30 (gain 0.000) with the boom at 0.001 m/s. In p1.py section B four shifts in a row gained 0.0. The own check 'with the slowest freed' only tests a boom at full speed.",
 "Derive the cap from the pace the machine was asked for, not from st.w (the last self.speed(hive, dev) with the leaver still counted, ignoring the slip). Drop vmax when the ring is empty and at the first bg that sees a new woman (own mark, LESSON 112). Add checks: leaving mid-halt, and an in-world shift end followed by an out-of-world fill."),
f("bug","An unconscious woman is walked round at full speed. Neither tick, speed nor own_pace looks at consciousness, so a limp woman goes round on the wrist cord at 0.9 m/s, gains tone, and the panel says 'She walks; the cord hangs slack'. That contradicts 'nobody is ever dragged' and 'the boom stops for anyone who stumbles'.",
 "verify/p7.py: put in sedated (nothing pinned), consciousness 0.24, body.unconscious True for 12 s, boom 0.66 -> 0.90 m/s, rest None, sat 0. dev_dynamo.py:73,86 and dev_loom.py:85 already treat unconscious or collapsed as down.",
 "In tick, treat n.body.unconscious or n.body.collapsed like energy under 0.2: rest = 'body' at once, up again only when she is awake and over RISE_E. Say so in _word and add a check."),
f("bug","A woman with a broken leg is walked at full pace, and the panel reports her shins and feet as whole. own_pace reads only energy. The 'legs' reading is a constant {'knit': 1.0} for all four parts, so the 'Shins and feet' widget never shows anything true.",
 "verify/p5.py: with l_shin frac True, body.mobility() is 0.57, but the boom stays at 0.87 m/s, 'Her own' stays 1.06 and legs reads knit 1.0 everywhere. VALUES['legs'] in dev_drover.py (line 691) does not read c at all.",
 "Scale her own pace by her leg condition (body.mobility() or its leg part, kept in the place's record beside e), so the round slows for her and the stumble maths follows. Read the bones widget from body.parts frac / hp (index fallback out of the world), or remove it."),
f("bug","Out of the world the ring does not know how tired she is, so near and far differ. A woman put in out of the world gets e = 0.8 from FRESH, and in bg p['e'] never falls while p['owe'] grows. The round therefore goes faster than its slowest walker, against the page's 'One rule'.",
 "verify/p2.py C: energy 0.42, own pace 0.685 m/s, walked at 0.90 m/s. D: three women at energy 0.6, 3 game hours, refusal 0.15 in both: far tone 0.604, near tone 0.565 (gain 0.204 against 0.165, 24 % more).",
 "Let bg reckon pace from e minus owe and the natural tiring, and start a woman nobody has seen from the entry gate's floor (0.4) rather than 0.8, or from a mirrored energy if the index has one. Prove near = far on tone with a check that starts below full energy."),
f("minor","Junk in a saved proc.s does not heal: it raises an error every beat for as long as the device stands (LESSON 74). A junk slip_t in the future stops the ring for good.",
 "verify/p2.py E: proc.s = None, {}, [None,1,'x'], [{}] or a record with wrong types gives 20-30 reported errors in the first 10 s and 41-70 in the next 20 s (TypeError / AttributeError / KeyError 'rest'). proc = {'slip_t': 1e300} gives boom 0.0 throughout. Every junk st case was fine.",
 "Make place() and look() rebuild a record that is not a dict or lacks or mistypes a FRESH key, reset a non-list s, and ignore a slip_t later than now."),
f("minor","One strike is counted many times. Every time a third woman sits down again, 'stall' fires for all and a 'strike' note is added, with no floor in time. The notes saturate the Cantor's answer (alloc.py:207, Lung fit x0.3 from two) within one session.",
 "verify/p8.py, unpinned angry women, one 3.9 game hour session at 1x: 21 / 27 / 24 stall events and 2 to 6 strike notes a woman for seeds 7 / 8 / 9. With the third sitter's flag pinned to flip every second (p7.py): 15 strikes each in 40 s.",
 "Count a strike once a session for each woman (a mark in her place's record), and give the stall event a floor in real seconds."),
f("minor","'Still to walk' ignores the session's end, so it promises longer than she can be held.",
 "verify/p7.py: tone 0.41 shows 'left: 6 h 7 min', while the session is capped at 4 game hours and her end_t is under 4 h away. VALUES['left'] uses left_h only.",
 "Show the sooner of left_h and the time to her end_t."),
f("boundary","The care verb 'Cool her feet' answers 'Cool gel over her sore feet'. A gel spread on the feet implies her footwear is off and something wet is on her, against 'clothing never taken, nothing wet' (decisions.md 2; LESSON 121 for words). The verb is not in CONTROLS 4.1.7, and it draws the hive's food stock (gel = nutrient pods, ECONOMY 2.2). The cell's answer also says 'with a wet click'.",
 "dev_drover.py:604 (label, draws gel 0.2); klines/drover.py DONE ('drover','salve') and ('drover','cell'). The words suite passes, so this is a reading finding, and a mild one.",
 "Use a dry act over the shoes that does the same (for example, rest each foot in turn on the kerb, or a dry cool pad against the ankle of her boot) and do not draw gel. Drop 'wet' from the cell's line."),
f("minor","Going live turns three checks of test_hollow_safety.py and one of test_hollow_framework2.py red that are green on factory-next, and neither the report nor needs.md mentions them. All four look like suite or design conflicts, not faults of the ring, but the merge will go red.",
 "Base 46b0af4b against 78db1f0e. safety: 'no kind declares a player's verb named for harm' ([('drover','lock')]: 'lock' is in devices.HARM_WORDS, while integration 2.2 orders lock:release); 'drover: nothing undeclared ... reaches it' (hits 0; the only difference is st.clue, which the panel engine writes at the first open, verify/p9.py); 'each refusal is counted' (cause not traced). framework2: 'a stand-in kind's bodies sit on its spec's slot cells' finds 0 devices.",
 "Route to the coordinator in needs.md: exempt a verb declared 'release' from the 'lock' harm word (or rename it in the design), ignore st.clue in the safety suite's comparison, and take kitm's framework2 repair (LESSON 132).")],
checked_ok=[
"All 16 commits read as a whole diff; every one signed, attribution right, no model name elsewhere; owncheck CLEAN (7 files).",
"Every player verb pressed from the panel, seen and hidden: each does what it says to the state, no session end rises, the hidden player raises no alarm even 60 s later; jam and overload refused with somebody held; ratchet, pin, cuff in order; the player cannot restart.",
"Walks at three new fuzz seeds: no harm started or intensified by any verb, dial or junk message; a way out from every state.",
"I-CARE: the verbs against their twins, with the Cantor held and deciding: nobody worse. This part of S4 did run before the suite's crash, contrary to the builder's report. The FAILED-deck part is still unproven (ECO._fail is gone, and my emulation did not darken the deck).",
"Closed forms: 1 far step of 3 game hours equals 100 steps (tone, angle, energy owed).",
"Three sitting stop the round, no torque stops it, the slip passes 15 kg, daylight hope 0.02 a game hour, F4 ends only lowered.",
"Junk in st heals; the device record is valid JSON mid-round; a broken ring regrows with a clean proc and st; a locked ring is restarted unseen after 3 game hours.",
"Vital floor over all bodies, near and far, on fp/wp28's suite: no failure.",
"Every line, thought, log, persona and the page read: adults, clothed, nothing sexual or reproductive, no harm verbs; the only wording points are in the boundary finding."],
tests=[dict(name=n,result=r) for n,r in [
("test_hollow_kind.py --kind drover, date seed and FUZZ_SEED 991, 40417, 7770123, 55","PASS"),
("same runner, newest (fp/wp31r merged in a scratch tree)","RED, 2: G4 pregnant woman refused by put / put_record - the known shared gap waiting for kitd; 134 ok"),
("test_hollow_kind.py --world","NOT RUN: still no such option in fp/wp31r. The builder's own world script in a real session: PASS"),
("test_hollow_registry, _panel --kind drover, _lines, _words, _captive_mind --no-world; check_mind","PASS"),
("test_hollow_controls_fuzz.py --kinds drover (date seed; then 3 new seeds with --skip S4)","RED only in the suite's own F-8 and S4 (ECO._fail); all drover walks pass"),
("test_hollow_floor2.py --kind drover (fp/wp28, scratch merge)","PASS"),
("test_hollow_castes2.py --kind drover --unit (fp/wp23, scratch merge)","PASS, 40 checks"),
("test_hollow_minds2.py","RED, 1: 'no factory kind is live yet' - false by construction for any live kind"),
("test_hollow_cantor2.py --kind drover (timed)","RED, 3 timing checks; the same 3 red on factory-next"),
("test_hollow_safety.py","RED: 3 checks more than factory-next (last finding); the other reds are the base's"),
("test_hollow_framework2.py","RED, 1; green on factory-next (last finding)"),
("test_hollow_growth.py, test_hollow_background.py","RED on both trees; no failure names the drover. The lists are not identical: several of the reds are timing checks"),
("test_hollow_saves.py, test_hollow_creative.py","PASS"),
("own probes verify/p1.py to p9.py","findings above")]],
notes="Fix first: vmax (it silently disables the machine), then unconscious and broken-legged walkers. None of these is caught by the generic suites, so each needs its own check in tests/kinds/drover.py. The strike and near/far numbers come from the stand-in hive, not a real world. For the coordinator: G4, F-8, S4's ECO._fail and minds2 M4 are shared reds, not the ring's. The client side and the pictures were not looked at here. Probes: run python3 -B verify/pN.py <worktree root>. Scratch worktrees removed; nothing committed.")
json.dump(v,open(D+"verdict_server.json","w"),indent=1)
m=["# WP-D3.6 drover, server side and mind: "+v["verdict"],"","Checked: fp/d3-drover at 78db1f0e against factory-next 46b0af4b.","","## Findings"]
for i,x in enumerate(v["findings"],1): m+=["","### %d. (%s) %s"%(i,x["kind"],x["problem"]),"","Evidence: "+x["evidence"],"","Fix: "+x["fix"]]
m+=["","## Checked and right"]+["- "+x for x in v["checked_ok"]]+["","## Suites"]+["- %s: %s"%(t["name"],t["result"]) for t in v["tests"]]+["","## Notes",v["notes"],""]
open(D+"verdict_server.md","w").write("\n".join(m)); print(len(v["findings"]))
