import json
D="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-lung/"
f=lambda k,p,e,x:dict(kind=k,problem=p,evidence=e,fix=x)
V=dict(verdict="FAIL",findings=[
f("bug","An untouched ring near the player strikes almost without pause: the hive stutters about once a minute and its rhythm lies on the floor (0.30) for the whole session, while the same ring out of the world gives 0.61. The strike is meant to be a rare act of solidarity; here it is the normal state, it wears every machine that runs on rhythm at each stutter, and near and far are two different lives (economy H6 asks for a mean rhythm of at least 0.5).",
 "verify/probe_days.py (390 s, about one session, nerve 0.6, seeds 21/77/405, nobody touched): held 2 days: 5/7/6 stutters, mean rhythm 0.31/0.30/0.30; 4 days: 6/5/5, 0.30/0.32/0.31; 8 days: 2/3/4, 0.46/0.39/0.33; 20 days: 3/2/5, 0.38/0.47/0.31; far 0.61 each. verify/probe_balance.py: all 8 other seeds of 'rested' women 4-5 stutters in 330 s, mean 0.30-0.31; only the hushed 'calm' profile keeps 0.51-0.58. Cause, verify/probe_abl.py: dev_lung.scores gives strike 0.7*resist + 0.3*stub - 0.1 = 0.60-0.72 for women with anger 0 (resist rests at about 0.8 at 2 days) against breathe 0.16-0.32. Taking away the added 0.35 pull of a stranger alone does not cure it (4 stutters, mean 0.30). The own checks run with mind=False, so no suite sees it.",
 "Make a strike need a cause: score it on what lifts resist above its resting value (anger, being moved or parted, a tied neighbour who has just refused), with a clearly lower base, and make each refusal cost her a rest before the next. Bring STRIKE_BG and the near share into line. Add an own check with mind=True over a whole session and several seeds: an untouched ring keeps a mean rhythm >= 0.5 and near = far within a stated bound; an angry, tied ring still stutters."),
f("bug","Lifting the masks or stilling the lung takes nothing from the vine beds, although the panel says it does. The ledger counts every seated woman as a pacer, masked or not.",
 "verify/probe_vine.py: gel made in 4 game hours 2.4080 with the lung breathing and 2.4080 with it stilled; the panel reads 'x1.72' and 'x1.00'; eco['pacers'] is 6.0 in both. economy.py 2453-2471 sets eco['pacers'] from the occupants, 2805 multiplies the gel by it. Same for masks lifted by fear or nausea.",
 "In Lung.work, where the rhythm line is already written after the settle, also write eco['pacers'] = the masked pacers (0 when still or stopped). The next settle recomputes it from the seats before the gel is made, so also route the shared part through needs.md (the settle should ask eco_units(dev, 'rhythm')), and add an own check of gel with masks on and off. Until it holds, the panel must not claim it."),
f("bug","A damaged private record of the masks never heals: every tick and every work raises, for ever.",
 "verify/probe2.py 'junk saves': dev['proc']['s'] = None, 'x', nan, inf, {}, True, a number, [None]*6, [{}]*6, [{'on':1}]*6, ['a']*6: 30-35 reported errors in 5 s and the same again in the next 5 s (TypeError/AttributeError in pr(), KeyError 'on'/'w' in slots_of/pacers). LESSONS 74: junk in a save must heal, not raise every beat. The other 11 keys (v, rh, per, ph, sync, stut_t, stut_u, brk, log, halt_t, off) heal.",
 "In Lung.pr(): if s is not a list make it one; replace every entry that is not a dict by _place() and fill missing keys from _place(). Let slots_of do the same for reading. Add the cases to the own checks."),
f("minor","The first steps of 'Still the lung' already cost the whole hive its rhythm and pneuma, but carry no attribution tag; only the third valve does (audit F1(1): every effect a player's verb causes).",
 "verify/probe2.py: after decouple alone eco['sab'] is {}, three game hours later rhythm is 0.33 and the need for rhythm 0.91; it stays so until a Wright comes (3 game hours if unseen). In the runs made, I-CARE found nobody worse for it.",
 "In do_decouple (and unmask, if the coordinator reads F1 that way) call ECO.tag for line:rhythm, line:pneuma and deck:1 for the hours until the unseen restart. If '(step)' is meant to stay untagged, have that said in needs.md."),
f("minor","After a Wright has restarted a stilled lung the panel says all is well while both lines are still held at their floors for the rest of the two hours.",
 "verify/probe4.py: restarted after about 1.2 game hours: 'It draws one breath for two of theirs, 9.9 s long.', 'gives 0.252 a game hour', waits False, while pneuma is 0.0 and rhythm 0.30 and two holds live on. ECONOMY 2.11 says a hold lasts 'h, or a Wright's chore'.",
 "Either lift the lung's own holds in restart (ECO.mend) or keep them and say so: a word such as 'The pipes are filling again' and gives 0 while _live_holds has one of its lines."),
f("minor","When the floor eases a failing woman, her panel gives a wrong reason for the lifted mask.",
 "verify/probe4.py: Lung.ease lifts with why='sick' whatever fails, so the panel reads 'It lifted by itself: she felt sick.' for blood loss, cold or exhaustion too.",
 "Give ease a reason of its own (for example 'spared': 'It lifted by itself: her body needs rest.') and let fit_mask lay it on again as today."),
f("minor","The panel's values gate has no margin.",
 "devkit gate.py, timed lane, load about 20: 0.332, 0.328 and 0.295 ms against 0.3; test_hollow_panel.py 0.338 and test_hollow_panel_kind.py 0.408 in the light lane. vals() runs 6 times for the held tab and costs about 0.023 ms each, so most of the pass is not vals(). A quiet-machine run was not possible.",
 "Work out the ring-wide parts of vals (ring, way, stutters, pipes, lines) once a pass instead of once a place, then rerun on a quiet machine."),
f("minor","The docs page leaves out parts the template asks for.",
 "docs/hollow-kinds/lung.md has no word on the six modes of her mind and the two events, the lines keys, the looks (membrane, breath) and their presets, the names of the two sequences, the framework verbs (override 'Lift every mask', the overload pair), the sounds or items. Template 2.0 lists them.",
 "Add those sections from the row and the Controls table; correct the vine and strike sentences with the fixes above."),
],checked_ok=[
"Exactly the seven files; owncheck CLEAN; all 11 commits signed",
"F5: no write to her body, no follow, no paced, no verb or dial that raises her breathing",
"Mask stops at fear, nausea and blood oxygen; never masked under 94 in the own check; a mask lifted by hand stays off until a Wright",
"Closed form out of the world: 90, 300 and 390 s in 1, 3 or as many steps as seconds give the same rh, per, ph; sessions ending inside a long step too",
"Out of the machine by panel, freed, dark, record, bound: her place and mask record cleared; by floor the mask is cleared too, though let_out reported true while the probe still found her held (not followed up)",
"Still sequence: refused out of order, both lines at their floors with tags and 0.10 alarm, works a second time after a restart; one-way dial refuses upward and junk values",
"Stutter: at most one a minute under a flickering flag; the first one is named, ties and knowledge spread",
"No power, stop, jam, broken: no pneuma, no rhythm, no masks",
"Content boundaries: every new string of the row, the lines, the panel and the page read; no breach found",
],tests=[
dict(name="test_hollow_kind.py --kind lung, seeds 11, 202, 9091, 31337",result="rc 0 at each; 138 ok, 0 failed, 1 skipped in the three read (chores.py not in the game)"),
dict(name="lines, words, minds2 --kind lung, captive_mind --no-world, check_mind",result="pass"),
dict(name="test_hollow_saves, test_hollow_creative (heavy)",result="pass"),
dict(name="test_hollow_controls_fuzz --kind lung",result="as shipped FAIL only at S4 (economy._fail does not exist); with that name shimmed in memory, seeds 5 and 77: rc 0, 60 walks each, I-CARE clean, but 0 verbs judged on the FAILED deck"),
dict(name="test_hollow_panel, test_hollow_panel_kind --kind lung",result="FAIL, 1 line each: values 0.338 and 0.408 ms against 0.3 (light lane, loaded)"),
dict(name="devkit demo/panel/gate.py, timed",result="FAIL 0.332, FAIL 0.328, pass 0.295 ms, load about 20"),
dict(name="test_hollow_registry",result="FAIL, 2 lines (dump_kindspec equality; kindspec loads life.mind); the builder names shared code, not rerun on the base by me"),
dict(name="test_hollow_cantor2, test_hollow_economy, test_hollow_panel_math",result="FAIL: time limits under load, and in cantor2 also the purity line (same life.mind import); not rerun on the base by me"),
dict(name="test_hollow_background",result="FAIL, 12; factory-next also 12, same checks"),
dict(name="test_hollow_growth",result="FAIL, 9; factory-next fails the same U6 and W1 checks"),
dict(name="--world, floor2, castes2, balance",result="NOT RUN: not on factory-next"),
],notes="Main reason for FAIL: the first finding; in play the hive's great clock would stand at its floor whenever the player is near. It was measured on the stand-in hive with the runner's women, not in a real session: the kind has not been seen in one by anybody, and the vital-floor and castes suites could not be run. The builder's report is otherwise borne out by what I reran. The probes are in runs/d1-lung/verify; the logs in runs/d1-lung-v/logs. I changed nothing in the repository and removed my worktree.")
json.dump(V,open(D+"verdict_server.json","w"),indent=1,ensure_ascii=False)
o=["# WP-D1.2 lung: server verdict (head 419ffa04): "+V["verdict"],"",V["notes"],"","## Findings"]
for i,x in enumerate(V["findings"],1): o+=["","### %d. (%s) %s"%(i,x["kind"],x["problem"]),"","Evidence: "+x["evidence"],"","Fix: "+x["fix"]]
o+=["","## Checked, in order"]+["- "+c for c in V["checked_ok"]]+["","## Tests","","| run | result |","|---|---|"]+["| %s | %s |"%(t["name"],t["result"]) for t in V["tests"]]
open(D+"verdict_server.md","w").write("\n".join(o)+"\n"); print(json.dumps(V,ensure_ascii=False))
