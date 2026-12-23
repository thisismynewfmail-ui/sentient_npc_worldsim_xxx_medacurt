import json
D="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-vigil"
P=D+"/verify/"
f=[]
def a(kind,problem,evidence,fix): f.append(dict(kind=kind,problem=problem,evidence=evidence,fix=fix))
a("bug","The frame loop works once in a lantern's life. When its two game hours run out, or a Wright serviced it, work()/service() put loop and jn back to 0 but never re-key the timing lock. The junction opens again and then 'catch' is refused for ever ('It is already open.'), so the sequence hangs at step 2 until the hive happens to find the forced lock.",
 "verify/probe5.py (branch merged with factory-next edca05be): round 1 junction/catch/close all ok; 2.2 gh later junction ok, catch -> precondition 'It is already open.', close not offered; the same in round 3 after k.service(). dev_vigil.py never calls panel.rekey (grep). LESSONS 5 and 108 ask for it.",
 "Call P.rekey(H, hive, dev, 'loop') where work() ends the loop and in service() (whenever jn goes back to 0). Own check: loop, wait 2 gh, loop again.")
a("bug","Near and far are not one life for her energy, and the panel's forecast is wrong in the world. In the world Body.tick takes its own waking drain (about 0.046 a game hour) on top of the lantern's 0.05; bg, catch_up, left() and vals know only the 0.05. A watched woman tires almost twice as fast as an unwatched one, and 'It burns another' promises hours she does not have.",
 "verify/probe1.py P27: the same woman after 6 gh: energy 0.312 near, 0.588 far. probe2.py P27b: at energy 0.6 the panel says 7 h 58 min, she goes dark after 4.66 gh; at 0.45 it says 5 h 57 min, dark after 3.1 gh near, 6.0 gh far (probe3.py). At 0.9 she goes dark by energy at 7.78 gh, before her shift ends. The module's docstring claims 'a watched and an unwatched woman live the same shift'. Handbook 01_server.md's catch_up adds WAKING; fp/d2-yoke has LIVE_H for it.",
 "Add the waking drain 0.045 x (1 + 0.8 x exertion) to the rate used by advance() without a body, by left()/watch's `left` and by catch_up; keep tick's own subtraction at the lantern's share. Own check: near against far energy, and the forecast against the hour she really goes dark.")
a("bug","She reports the hive's own captives as runaways. strangers() leaves out only percepts with hollow, mask or held; hooks.percept sets 'held' for a device, a tether and a crown only. A woman shut in a pen, a ship's catch set down on the pad for a Keeper, and a captive on a gallery stand count as 'a runaway': her hope leaps, the glass flares, hollow_seen runs and the units are alarmed again and again.",
 "verify/probe3.py: a captive 6 m away for 100 s, percept made by the real hooks.percept: pen 3, taken (with an order) 3, gallery 3, loose 3, tether 0 sightings sent. alien_actions.stage_of tells them apart and alien_mind._look uses it. Reach in real plans (verify/dist.py): the pad's centre is 9 m from the gate lantern; in a large hive gallery stands are 12.6-14.9 m from three lanterns, whose light goes to 14. Line of sight to the stands was not checked.",
 "In strangers(), for a percept with 'taken' ask alien_actions.stage_of(H, person) and keep only 'loose' (skip 'displayed' too); vals() may list the others as held. Own check for pen, taken with an order and gallery.")
a("bug","The per-kind runner of today's factory-next is red on this kind: after one long first step the lantern shows light 4 instead of 11. settle() takes one second for the first step because lt_t does not exist yet.",
 "tests/test_hollow_kind.py --kind vigil on the branch merged with edca05be, seeds 7, 911, 31337 and the day's: FAIL U8 'dev.st.lt: one 395 s step 4, 395 one-second steps 11'. verify/probe1.py P1: one 395 s step 4.0, two or more steps 11.0. Every lantern begins like this in a hive nobody is near.",
 "Give settle() the step it covers (work and tick know dtc), or set pr['lt_t'] when she is seated, bg's first sight of her included. Merge factory-next and run the runner again.")
a("bug","In the world she often never learns that her light went out. work() and tick() both advance the same record; if work() is the first to pass the dark moment, tick() finds s['dark'] already set and raises no 'dark' event: no line, no feeling, no memory, and no 'Her light is out' in the log.",
 "verify/probe1.py P2: tick first -> ['dark'], work first -> []. With tick each second and work each NEAR_EVERY = 1.0 s at random offsets: lost in 27 of 60 runs. The runner's bed always runs the bodies before the beat, so the suites do not see it.",
 "Let go_dark() mark the dark as untold and let tick() say it once, whoever found it; write the log line in go_dark().")
a("minor","'Give her water' is offered and works on an unconscious woman ('She drinks from the spout.'); the Drone's water does the same (LESSONS 120).",
 "verify/probe2.py P13: unconscious True, offered, ok, thirst 0.4 -> 0.1.",
 "when= / do_water / drink(): refuse or skip while n.body.unconscious.")
a("minor","While she dozes or lies unconscious on the perch the panel says 'Sending' and 'What she looks at, the Cantor sees.', and her eyes go on straining at the full rate though they are shut. The page says that dozing blinds the relay; see() does stop there, lamp_word() and advance() do not know it.",
 "verify/probe2.py P30: one game hour in doze: eye +0.075, word 'sending'; unconscious: word 'sending'.",
 "A word of its own (asleep) for doze and unconscious in lamp_word, said, train and lens; no eye strain while her eyes are shut, or say on the page why it goes on.")
a("minor","A half-written place record in a save never heals: place() checks only that it is a dict, so a missing key raises in tick() and work() every second for good and the care verbs answer 'Nothing happens.' (LESSONS 74).",
 "verify/probe1.py P15: proc.s = [{'nid': <her>}] -> 40 errors in 20 s, KeyError('eye'), perch refused; 't0': 'x', 'rep': None -> 20 errors in 20 s.",
 "In place()/seat() fill in FRESH's missing keys and replace values of the wrong type.")
ok=["owncheck: 7 files, CLEAN; all 20 commits signed",
"Row against the plan: block light 6, no power, conscious_floor 0, touch at the head (E4), rel/gd as in G-12, session 8 gh, stops at energy 0.15 and eye 0.6",
"Light 11/7/6/8-14; eye strain 0.075 a gh, the 60 s rest by day, a night's watch ends at 0.6",
"F-6: hidden player not seen, not relayed; test_hollow_creative green",
"Controls against 4.3.10: every verb there (seal names changed, reported), alarm blind +0.10 at once, shade record 0.03, close 0.05, free +0.35; care reserve holds the cell; one cell given, bank unchanged",
"Fuzz with three new seeds: no harm started, junk refused, exposure honest for the tick; release prefixes no worse",
"Modes come out of feeling: anger averts, hope flares and guides, fear watches, sadness despairs",
"Words, persona, page: nothing sexual, no child comparison, nothing wet; check_mind, words, lines green",
"The builder's account of safety 215 and 230 is right: only st.clue differs, and REFUSED holds 565 keys (past 500 the rest are lumped together)"]
t=[]
def r(n,x): t.append(dict(name=n,result=x))
r("test_hollow_kind --kind vigil, branch, seeds 7, 911, 31337","FAIL 1: U-C service (runner without chores.py), as reported")
r("the same, merged with factory-next edca05be","FAIL 1: U8 light after one long step (finding 4)")
r("the same with fp/wp23's files","FAIL 1: U8 only; U-C passes")
r("test_hollow_castes2 --kind vigil --unit (merged + wp23)","PASS")
r("registry","PASS on the branch and on factory-next; merged FAIL 1: 'kindspec in a clean interpreter loads nothing of the game'. Not the vigil's: kindspec.py:958 imports life.mind.EMOTIONS to check a live row's event feelings, so I expect it for any such kind that is live")
r("words, lines, devices, standins, saves, creative","PASS on both trees")
r("test_hollow_panel --kind vigil","PASS on the branch; merged FAIL 1: loot cell never offered, as in the next row")
r("test_hollow_panel_kind (merged)","FAIL 1: loot cell never offered (its scene does not fill the tray; probe4 proves the verb)")
r("minds2 --kind vigil, captive_mind --no-world, check_mind (merged)","PASS; captive_mind on the branch alone FAIL 1 (avert, guide, flare not reached), as reported")
r("controls_fuzz --kinds vigil, seeds 1337 and 90210, FUZZ_N 150 (branch)","FAIL 2 each, both the suite's (F-8 stand-ins, ECO._fail); walks clean. Seed 1337 printed 'a body died in a vigil despite the vital floor (hyperthermia)'")
r("controls_fuzz seed 4711, FUZZ_N 100 (merged)","FAIL on S4 ECO._fail, the suite's; no death printed")
r("test_hollow_safety","FAIL 5 on both trees; factory-next itself FAIL 3. The two extra are suite assumptions, checked")
r("test_hollow_economy","FAIL 1 on the branch, the merged tree and factory-next: its own 3 s limit under load (3.84, 4.05, 3.94 s)")
r("test_hollow_kind --world, floor2, balance","NOT RUN: no --world in the runner's options, floor2 not on factory-next or wp28-b2, balance (fp/wp29) not tried")
n="Server side only. FAIL for five bugs and three minor faults. No boundary breach is laid at this package. One shared fault touches a boundary: a stand-in body died of heat in a long fuzz step even at exertion 0.03, so commit 5932d9ae's 'no overheating in long steps' does not hold; it belongs to the framework (needs.md 1), and I did not trace that woman's case. The branch lacks today's factory-next; the merge has no conflicts. For the owner of kindspec: the registry suite's clean-import check goes red once this kind is live on today's factory-next. Not proven: a real session, line of sight from the lanterns to the gallery stands. Probes: "+P+"probe1.py to probe5.py, dist.py, heat.py. My worktrees are removed; nothing was committed."
v=dict(verdict="FAIL",findings=f,checked_ok=ok,tests=t,notes=n)
json.dump(v,open(D+"/verdict_server.json","w"),indent=1)
o=["# WP-D2.6 `vigil`: server-side verdict: FAIL","",n,"","## Findings",""]
for i,x in enumerate(f,1): o+=["%d. **%s** %s"%(i,x["kind"],x["problem"]),"   - Evidence: "+x["evidence"],"   - Fix: "+x["fix"],""]
o+=["## Checked and right",""]+["- "+x for x in ok]+["","## Runs","","| run | result |","|---|---|"]+["| %s | %s |"%(x["name"],x["result"]) for x in t]
open(D+"/verdict_server.md","w").write("\n".join(o)+"\n")
