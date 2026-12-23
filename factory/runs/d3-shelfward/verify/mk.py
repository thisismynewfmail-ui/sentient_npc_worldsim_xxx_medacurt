import json,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F=lambda k,p,e,f:{"kind":k,"problem":p,"evidence":e,"fix":f}
P="verify/p2.py (run from a tree holding fp/d3-shelfward + factory-next c838d9c + fp/wp31r + fp/wp23): "
v={"verdict":"FAIL","findings":[
F("bug","'Open the spouts' (care) is refused exactly when it is needed. With the basins dry and a woman hungry or thirsty (about 0.41 and up), the panel's monitor undoes the player's act as harm, answers 'Nothing happens.' and logs it as the kind's bug.",
 P+"mode dark_spouts. Water line 0 for 6 gh: thirst 0.41 -> refused, 'raised thirst rose: undone and refused - the kind's bug'; the same at 10 gh, and in the dark at 10 gh with hunger 0.45. At 1-3 gh it is accepted. Cause: exposure() returns min(rate, FED_MAX - her value), so easing thirst from 0.44 to 0.30 raises 'thirst' exposure from 0.01 to 0.05, while st.sp is still the dry value. Her eased body stays, so state and answer also disagree.",
 "dev_shelfward.py exposure(): give the machine's own rate (0 while the spout runs, else the fixed rate), not her remaining room; and let do_spouts/_fill set the spout bits it opens at once. Add a check: dry basins, hunger and thirst 0.45, act('spouts') ok."),
F("bug","A jammed niche does take women. The '-jammed-' reservation is wiped by background.moves -> _sweep in every full beat, after the device's work and before the Cantor decides, so the niche is offered again and a woman ends up behind a grille that never comes down.",
 P+"modes jamworld and jam2: after 60 of 60 full beats dev['res'] is None although st.jam is set; the next put goes to the jammed niche (index 2) and 300 s later she is still held there, grille open. _sweep lifts every reservation with no move or order behind it. The page, the tip and the verb's text say it takes nobody until a Wright's service. The kind's own check misses it because it runs hive='work', not 'full'.",
 "Do not rely on dev['res'] alone. Ask for a framework hook (a kind's barred slots, read by free_slot, put, put_record and the Cantor's snapshot) or have _sweep keep a kind's own mark; write it in needs.md. Until then refuse or move on a woman put into a jammed niche from the kind. Check it with hive='full'."),
F("bug","Women miss what happens on the tier (grille, dark, bowl, call). Stamps are rounded to 3 decimals but compared with the unrounded clock of her last tick, so a stamp that rounds down in the same clock moment as her tick is never heard.",
 P+"mode clock2, lift stamped right after her tick at the same clock: 199-200 of 200 lifts lost at clock starts 50000.0, 1234.0004 and 87583.68 (x1), 0 of 200 at 1234.0 (x1). p1.py events_lost: 0 of 40 heard at +0.0004. In the live order devices.step ticks her before the hive's work stamps, so every woman whose second falls on the beat is affected.",
 "Stamp dark_t, lift_t, bowl_t and call_t with the clock unrounded, or keep ah['seen'] and the comparison in the same rounding; better, count events in proc and let her remember the last count. Check it at a clock such as 50000.0 and 1234.0004."),
F("boundary","Women can die of heat in a niche during one long body step (decisions.md boundary 4: no device kills). The root is the framework's _body/lethal_step (the builder's needs.md 2), but the row's exertion 0.1 and warmth 1.0 make it more likely than the v1 kinds' 0.08 and 0.9.",
 "My 60-walk fuzz (walk seed 1970328090, log 105030_19780) and the panel gate (log 105030_19813) both print 'a body died in a shelfward despite the vital floor (hyperthermia)'. "+P+"mode heat, one body step, six profiles: at 1200 s 1 of 6 lived with exertion 0.1, 4 of 6 with 0.08, 5 of 6 with 0.05; at 600 s 5, 5 and 6 of 6. No death at 300 s or less.",
 "In the row lower exertion to 0.05 (inside the design's 0.05-0.2) and warmth to 0.9. That does not close it: devices._body must slice long steps or clamp the temperature inside Body.tick, and that must land before the kind goes into a world."),
F("boundary","A Keeper's put and round at the ward are worked with a probe wand at the grille instead of being watched. The catch-all service row '_' turns every unnamed job, the guiding ones included, into a named point.",
 "tests/test_hollow_chores.py: rc 0 on factory-next a2bab73, 3 failures on fp/d3-shelfward and on the merged tree, among them 'a guiding job (put, round) at a device with no row for it is watched, never a hand to her ([[shelfward, put, probe], [shelfward, round, probe]...])'. A tool tip is also 0.062 m over the footprint (0.05 allowed). decisions.md, 'Where a unit's hand goes'. The builder did not run this suite. kind_shelfward.js:89.",
 "Drop the '_' row and name only the jobs with a real point (water, bowl, crank, and service at the spring housing); leave put, take and round without a row so they are watched. If the first failure remains because the suite assumes no kind has rows, put that in needs.md."),
F("bug","The event 'learn' raises a feeling the mind does not have: 'defiance'. It has no valence, arousal or half-life of its own, and it stays in her emotions as an unknown key, so what the row promises (learning makes her defiant) does nothing.",
 "runs/devkit/demo/mind/check_mind.py --kind shelfward: FAIL 'every feeling of an event is one the mind has ... learn: defiance'. LESSONS 75 names this kind for it. p1.py two_days_60x finds 'defiance' in mind.emotions. kspec/shelfward.py:69; life/mind.py EMOTIONS.",
 "Use feelings that exist, for example pride or anger beside hope, and run the mind gate."),
F("bug","The ward's central idea never happens by itself: lying still together does not run the springs down. The wind only climbs to 1.0 and stays.",
 P+"mode together: 16 runs of two game days, ten women who all already know what the clicking is, four seeds and four moods. 'still' takes 4-14 % of their time, at most 4-8 at once; the wind never fell below its start (0.60-0.61) and ended at 1.00 every time. The page says stillness 'spreads niche by niche' and 'lets the springs run down'; only the knowledge spreads. The own check gets the effect by pinning still=1.",
 "Make stillness itself catch: raise the score of 'still' for each neighbour lying still and while the wind is seen to fall, and let the mode last longer. Add a check that an unpinned, wise, resisting tier brings st.w down, and that a frightened one does not."),
F("minor","The page says she is 'held at 18 C or more', but with the deck dark the niches cool to 15 C.",
 "DARK_C = 15.0 in dev_shelfward.py. p1.py dark_cold: 15.4 C after 400 s, cold exposure 1.3. selection.md's boundary rework ('held at 18 C or more') and economy_minds.md's comfort rule say the same as the page. Her body temperature did not fall in that run (37.7).",
 "Set DARK_C to 18.0, or keep the drop and get the coordinator's decision, then correct the page."),
F("minor","A damaged save raises errors every beat instead of healing.",
 "p1.py junk: proc.up {'3': 'soon'} raises in work() on every call; proc.thread {'at': 'q'} raises in vals(); proc as a list raises in work() and tick(). LESSONS 74.",
 "Drop entries of proc.up whose key is not 0-9 or whose time is not a number or None; read thread fields leniently; replace a proc that is not a dict."),
F("minor","The comment on _learn says the dark teaches the springs to every woman at once. No code does that.",
 "dev_shelfward.py:169; _learn reads only her own pacing and a neighbour's telling.",
 "Implement it (proc.dark with wind left teaches those awake) or delete the sentence."),
F("minor","For 30 clock seconds after a woman is put in, her grille stands open and she can be freed with no lock, although the code says whoever brought her drops it behind her.",
 "p1.py entry_open: g = 16 and 'free' offered at 0.5, 10 and 25 s, gone at 31 s. _lift(shut=True) sets up[k] = now + OPEN_S whenever the sap is good.",
 "With shut=True let the grille fall after a second or two, or change the comment and the page to say it stands open that long.")],
"checked_ok":["All 14 commits signed; the server, words, check and page files read in full at the branch head (not commit by commit; the client files only at the service row); owncheck CLEAN (7 files); no .pyc, no model names in the diff",
"Wind +0.004 a woman a game hour, still x(1 - 2.5), dark hold 0.1 a game hour, bled pawl, one step against 1200 (U8, own checks)",
"Sap is drawn by the lift only, not per head as well (0.0 in a game hour with ten women and no lift)",
"Hidden (creative) player: spouts, jam_open, bl_open, bl_pawl, prise, free and open_tier raise no alarm and leave no record, also when the bled tier opens later in the dark",
"No new women are assigned on a dark deck by the Cantor's snapshot (read in code)",
"On the newest factory-next one jammed niche no longer marks the whole tier jammed (ECO.jammed, read in code)",
"Prise, free and open_tier acted on and accepted in my probes; tumble and sigil offered and answered in the runner; lines, page and persona hold no sexual or reproductive word (suites and my reading)",
"Two game days at 60x with ten minds: 12 thread events, no memory stored more than once, everyone alive"],
"tests":[{"name":n,"result":r} for n,r in [
("test_hollow_registry, lines, words, devices, creative; captive_mind --no-world","PASS"),
("test_hollow_castes2 --kind shelfward --unit (merged tree)","PASS"),
("test_hollow_kind --kind shelfward (fp/wp31r cc91ddd, merged tree, seeds 1 2 3)","RED, 130 ok and the same 5 failed on each seed: U4 phrase and G4 x2 (pregnant woman not refused by put/put_record) are the known shared faults; U6 x2 'tumble' and 'sigil' change nothing but their record - the open lock is runtime state the runner does not see, so probably the runner's"),
("test_hollow_controls_fuzz --kinds shelfward, 60 walks, seeds 11 22 33","RED on S4 ECO._fail only (known); walks green; one run printed a death by heat"),
("test_hollow_controls_fuzz, 12 walks, seed 1523358903, without S4 S5 (merged tree)","PASS"),
("test_hollow_chores","RED, 3 failed; base a2bab73 PASS: a regression"),
("devkit check_mind.py --kind shelfward","RED, 1 failed: defiance"),
("devkit panel gate.py --kind shelfward","RED, 1 failed: a pass of the held tab 0.315 ms against 0.3, on a loaded machine; also printed a death by heat"),
("test_hollow_cantor2","RED, 2 failed on time, 3.053 ms; base 3.038 ms, the same 2: not a regression"),
("test_hollow_panel","RED, 1 failed: a timing limit on the suite's own demo kinds; base also 1 failed"),
("test_hollow_economy; test_hollow_panel_math","RED on their own run time only; base: economy also 1 failed, panel_math PASS (3 s, less load)"),
("test_hollow_minds2","RED, 1 failed: 'no factory kind is live yet' (known)")]],
"notes":"Not run: test_hollow_kind --world (I passed no --world; the builder says it did not exist), test_hollow_floor2, and any real world session. My probes ran on the stand-in hive, in a merged tree, not on the bare branch; background._sweep and the kind's files are the same there. The still, jam and clock results were measured with those probes only. G4 (pregnancy not refused at the doors) is open in shared code for every kind and must land before any world is made. Probes: runs/d3-shelfward/verify/p1.py and p2.py; logs: runs/d3-shelfward-v/logs."}
json.dump(v,open(R+"/verdict_server.json","w"),indent=1)
with open(R+"/verdict_server.md","w") as f:
    f.write("# WP-D3.3 shelfward, server and mind: %s\n\n"%v["verdict"])
    for i,x in enumerate(v["findings"],1): f.write("## %d (%s) %s\n\nEvidence: %s\n\nFix: %s\n\n"%(i,x["kind"],x["problem"],x["evidence"],x["fix"]))
    f.write("## Checked, fine\n\n"+"".join("- %s\n"%c for c in v["checked_ok"])+"\n## Suites\n\n"+"".join("- %s: %s\n"%(t["name"],t["result"]) for t in v["tests"])+"\n## Notes\n\n"+v["notes"]+"\n")
print(json.dumps(v))
