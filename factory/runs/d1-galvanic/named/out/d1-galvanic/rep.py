import json,subprocess
WT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-galvanic"
h=lambda x: subprocess.check_output(["git","-C",WT,"rev-parse",x],text=True).strip()
A=lambda n,r: {"name":n,"result":r}
d={"commits":[h(c) for c in ("118b0763","eacf3430","4872233b","6197211b","6686f0fa","842bd993")],
"summary":"17 of the 19 findings are repaired or, where the fault is in another package's file, tested and handed over in needs.md. Two are only partly mine to fix: the looms (2) need a change in alloc.py, and the skirt against the seat (14) cannot be cleared because the world draws a solid cube there. Finding 9 (broken goes dark) was already put right by factory-next edca05b; I confirmed it with a picture and a check. The package's own checks pass, but six suites that are green on factory-next, or expected green for this kind, are still red on this branch, each traced to the suite or the framework.",
"acceptance":[
A("test_hollow_kind --kind galvanic","RED: 176 ok, 5 failed (U-E heat, power, salt, water; U-C KeyError water). OWN section green. With runner.patch in a private tree: 0 failed (run before the last two small server commits)"),
A("test_hollow_kind --world","NOT RUN: the option is in the help text but the parser refuses it"),
A("test_hollow_panel_kind --kind galvanic","RED: 5 failed (4 I-PREFIX, 1 I-OUT). The 0.3 ms line failed twice on the loaded machine, once in the timed lane; after 842bd993 it passes at 0.256 ms"),
A("test_hollow_controls_fuzz --kind galvanic","RED: 6 failed (the same 5, and economy._fail does not exist)"),
A("test_hollow_registry","RED: 1 (kindspec imports life.mind for any live row with mind events); green on factory-next"),
A("test_hollow_chores","RED: 1 (the suite assumes no kind names a service point); green on factory-next"),
A("test_hollow_work_devices","RED: 8, all in the gallery section; green on factory-next"),
A("test_hollow_safety","RED: 3; 3 failures on factory-next too, the two listed verb-table lines the same, the third there not compared by name"),
A("test_hollow_ground (heavy)","RED: 4 (bank and looms of the medium harvest and archive hives), finding 2"),
A("test_hollow.py (heavy)","green, before the last two small server commits"),
A("test_hollow_economy","green in the first run; one wall-clock line red in the second (3.19 s for 3 s); timed rerun: ECO"),
A("devices, captive_mind --no-world, minds2 --kind, saves","green on the final commit"),
A("panel, panel_math, panel_client, lines, standins, holds, factory_client, people --no-browser","green, before 6686f0fa and 842bd993"),
A("words","green with the final texts"),
A("shaders (browser)","green"),
A("device gallery (browser)","all gates pass: 11 draws, 29,942 of 30,000 triangles, glow step 0.126"),
A("check_mind","0 failures"),
A("check_pose","0 failures"),
A("check_fit","RED on one line: body clear in endure, share, slump, open, panic, despair; skirt cloth 128 cm2 side and 105 cm2 back"),
A("owncheck","CLEAN, 7 files; every new commit carries a signature")],
"deviations":"The seat keeps a block-shaped hull instead of the narrow stalk the check asked for, because the world draws a solid 0.625 m cube at the seat. A cable colour left at its default follows the device's own glow. The third bar of her tab is now 'Bears' (I first renamed it 'Carries', which ran into 'Quality' in the picture). A woman's hand height on the plate follows her height by up to 3 cm.",
"blocked":"Nothing stops the package itself. Decisions needed from others: alloc.py (looms), the runner (runner.patch), the fuzz walker's empty pack, kindspec._event, the chores and work_devices suites, and a carpet-shaped block if the skirt is to be clear. All are in needs.md 1-27.",
"notes":"""1 refusal ended after a second: real, fixed. The refuser no longer gets her own drop/run; refusals now last 11 s at the median (were 1 s). Mutation red.
2 looms unstaffed: real, NOT fixed (alloc.py is not mine). Two changes tried in private trees; alloc_floor.patch gives looms 13 and 22 of 37 looks and turns the archive hive green, but the harvest hive's lowest bank goes from 0.23 to 0.09.
3 energy of women let out of the world: real, fixed by a debt settled when she is met. Mutation red. Loom and dynamo look the same by reading only.
4 water: real, fixed: a factor of the power, dry under 5 %, wet again over 30 %. Mutations red.
5 restart chore offered when it cannot catch: real, fixed. Checked shut and open.
6 shared suites: real as facts, not mine to edit; needs.md brought up to date. The panel_kind and fuzz lines are put down to the walker's empty pack: that proof is the builder's earlier one, I did not repeat it.
7 crack heard only at one seat: real, fixed (pos). Mutation red.
8 empty string lit: real, fixed. The new check also found an empty pile faintly lit; fixed.
9 broken stays lit: already fixed by factory-next edca05b; nothing done twice. Picture and check.
10 cable and arc colours unread: real, fixed. Mutations red.
11 switch up leaves the tail lit: real, fixed. Mutation red.
12 forearms on nothing: real, fixed: a bone arm with a quilted cushion, mostly within 2 cm of the forearm at 1.50, 1.67 and 1.92 m; under the elbow of a tall woman the gap is wider.
13 loose ends: real, fixed: arms, cord, tail, claws, pile foot, root.
14 fit: body part real, fixed. The skirt part cannot be cleared: the bare cube alone gives 351 and 118 cm2, mine 128 and 105.
15 cheap near parts: real, improved within the budget. The seat is still the plainest part.
16 open and share not posed: real, fixed. In the gallery the women look at the camera, so the share turn was measured on the model (47 degrees toward the weaker neighbour).
17 beacon and outline at both ends: real, fixed with layoutOf. Removing it breaks the check script, so that mutation is red by a crash, not by its own line.
18 shots tool ignored the power: real; replaced with the checker's tool. New sheets in sheets/repair.
19 label: real, fixed, seen in a panel picture.
Open point of the coordinator: bridging a woman who shares still raises her neighbour's draw by what she carried. LESSON 21's form is kept.
118b0763 is a merge of factory-next edca05b."""}
import sys
d["acceptance"][10]["result"]=d["acceptance"][10]["result"].replace("ECO",sys.argv[1])
json.dump(d,open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/repair_report.json","w"),indent=1)
