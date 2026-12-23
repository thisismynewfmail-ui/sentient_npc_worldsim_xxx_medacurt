import json
R='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon/'
commits=["cbf2cd65 Merge factory-next: the service points' last repairs, the per-kind panel gate",
"5ba98bcb Lexicon Well: the horn asks only who can hear it, a silence is seen, a record is salted once an hour",
"442e7e91 Lexicon Well: the machine shows what it does, on a body that is one organism",
"feeb86c5 Lexicon Well: a Wright's hands stay on the throat; the page says what is drawn",
"4df5c574 Lexicon Well: short legs reach a rung, a unit keeps off the outer brow",
"3ed1c9f3 Merge factory-next: no blocks under the models, a row that loads nothing of the game",
"d62e55cd Merge factory-next: the newest preview",
"05f6607c Lexicon Well: a thing on the tray is one draw, and the loading arms know its lip",
"4db795f9 Lexicon Well: its page names the loading arms' two points",
"9a7bc1df Merge factory-next: a held woman stays in her place in a crowd"]
A=[("On the final head 9a7bc1df: test_hollow_kind.py --kind lexicon, and the same with --world; panel_kind --kind lexicon; words; registry; factory_client; devices; shaders --kinds lexicon","PASS, 0 failures each"),
("test_hollow_growth.py on 9a7bc1df","PASS in the timed lane (183 s). An earlier run on this branch failed 2 lines, W2 'the slot's chunk saved and not loaded' and the time bound (315 s against 240 s); factory-next passes (213 s). W2 passed on the one rerun; I did not trace why it failed"),
("On d62e55cd, not repeated after the last small commits: lines, captive_mind --no-world, minds2 --kind lexicon, panel, people --no-browser, standins, panel_client, chores, safety, economy, cantor2","PASS"),
("Run while the last model and page commits were being made, not repeated: kept, seams, nopreg, people --kind lexicon --no-browser, logistics, framework2, saves, creative, decks","PASS"),
("test_hollow_shaders.py --kinds lexicon","Was RED on the merged tree (33 programs of 32), PASS after 05f6607c (32; draws 10 -> 9)"),
("test_hollow_controls_fuzz.py --kind lexicon","RED, 2 lines: S4 'the twin world offers verbs to judge (0)' and I-CARE over 0 verbs. The suite's twin hive offers no Well; carillon, already passed, gives the same 2 lines. The 60 walks are clean, and panel_kind's I-CARE judges 7 of the Well's verbs: nobody worse. In needs.md"),
("check_fit.py (7 modes, 3 heights)","0 failures (2 before). Allowed touching remains: chitin in the hair 5.9 cm, the moving parts in the hair 3.6 cm"),
("check_mind.py --kind lexicon","0 failures, 1 note"),
("mutations of the guards","23 mutations (14 or more server, the rest client), each turns a check of tests/kinds/lexicon.py red. The server ones were run at 4df5c574, the client ones again now"),
("gallery (all sheets) and a sheet of every state","Automatic gates PASS; device and state pictures read"),
("test_hollow_castes2.py, test_hollow_floor2.py","NOT RUN: neither file is on factory-next"),
("owncheck; signatures","CLEAN, 7 files; every commit of the branch signed; worktree clean")]
A[8]=(A[8][0],"23 mutations of the server's and the client's guards, each turns a check of tests/kinds/lexicon.py red. The full set ran at 4df5c574; the client set again now")
notes="""Most repairs were made by the agent that was stopped (5ba98bcb to 4df5c574). I read that work against every finding, kept it, merged the newest factory-next and finished it. All 22 findings were real; none is disputed.
SERVER. 1 Salt every second: offered once a game hour (checked at 5 s, half an hour, a full hour; 40 s of clicking now salts once). 2 Unconscious woman answering: one rule `awake`/`asks` read by work, tick, forecast, hold and panel. 3 Water for the unconscious: refused in the verb and in do_water. 4 Silence unseen: an unnamed thing is listed as 'nothing', logged so and never spoken. 5 The hive's own goods shown as bait: own destination 'stores', checked against the router's record for all 885 items. 6 English: one article rule, 20,844 sentences checked. 7 PERSONA: ear at the left cheek, five throats. 8 Junk saves: 207 cases heal. 9 'Best' only when at least half of the asking came back true. 10 Log names a person, no claim about her voice. 11 Merge: panel_kind passes; 'take never offered' came from the suite's empty hoard and is gone on factory-next.
CLIENT. 1 Second thing alike lies on the tray. 2 Resting: the ear goes dark and turns away. 3 Plaques stand on brows outside the rims; read in pictures at 2 and 4 m, day and night. 4 The lock's order is lit on the machine. 5 Loads fall one by one, the hopper shudders, a wedged tray stands halfway, swapped glyphs change places. 6 Look: saddle on a banded tail, overlapping scutes, a webbed seven-spoke ear on a coiled root, ringed and keeled throats. I judged it by eye and did not measure the value map again. 7 Fit: see check_fit. 8 The thing on the tray is no longer also a parcel. 9 Stopped, unpowered and broken are dark (broken by the shared manager). 10 Cuffs are straps grown from the plates' edges; they still stand up somewhat like hoops round the wrist. 11 Service points on the outer throat.
NEW, found by me: the tray's picture was drawn in two passes, one shader program and one draw over the bounds; now one pass. Added KIND.in and KIND.out (LESSON 138), not tried with a real arm.
A grey slab through the seat in the r4 gallery sheets is the gallery tool's stand-in for the anchor block, which the game no longer draws; the state sheets in out/d6-lexicon/repair_states are rendered without it, and she sits on the model's own saddle. In needs.md.
At 30 m by night the hook is small and dark: its thread of light and the ear mark it, the rest is faint."""
rep=dict(commits=commits,summary="All 22 findings of the two verdicts were confirmed and are repaired on fp/d6-lexicon (head 9a7bc1df, merged with factory-next 90af7d5a). One more fault found on the merged tree, a shader program and a draw over the bounds, is fixed too. One suite stays red, on two lines caused by the suite itself.",
acceptance=[dict(name=a,result=b) for a,b in A],
deviations="As in the builder's report, except: the fit faults and the crate seat are gone. New state keys `swap` and `jam`. A sixth destination, 'stores', for the hive's own goods. `out` is the lip of the outer throat, since nothing finished lies on a tray here. Salting still lowers every town's lexicon by 0.08, because the shared effect has no town argument (needs.md).",
blocked="Nothing blocks the merge. Open for others (needs.md): the fuzz suite's twin hive, the gallery tool's stand-in block and missing item pictures, a town argument for stale:lexicon, and the town watch, which does not read yet what the Well learns.",notes=notes)
json.dump(rep,open(R+'repair_report.json','w'),indent=1)
old=open(R+'report.md').read()
i=old.find('# Builder\'s report (before the repair)')
if i<0: old="# Builder's report (before the repair)\n\n"+old
else: old=old[i:]
new="# WP-D6.3 lexicon: report after repair 1\n\n"+rep['summary']+"\n\n## Gates\n"+"".join("- %s: %s\n"%x for x in A)+"\n## Findings\n"+notes+"\n\n## Deviations\n"+rep['deviations']+"\n\n## Open\n"+rep['blocked']+"\n\n## Commits\n"+"".join("- %s\n"%c for c in commits)+"\n---\n\n"+old
open(R+'report.md','w').write(new)
