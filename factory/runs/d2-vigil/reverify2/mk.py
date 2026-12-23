import json
v={"verdict":"FAIL",
"findings":[
{"kind":"bug","problem":"Client finding 4 is only half fixed: in the game the junction's clue is still not on the machine until somebody has opened a panel on it (or used a verb). The halos round the crown's eyes work, but the server publishes st.clue = 0, so there is nothing for them to draw. The page still says the clue 'can be watched on the machine itself, from every side, before the panel is ever opened'.",
 "evidence":"dev_vigil.py st0() returns \"clue\": 0. devices.state() cuts the clue only while st.get('clue') is None, so it never does so for a vigil. runs/d2-vigil/reverify2/clue.py, on the branch and merged with factory-next 90af7d5a: record 0, tile 0, still 0 after 3000 more steps; after the first verb {'loop': 1.457}. With the key removed from st0's result the tile carries {'loop': 1.457} from the start. The repairer's pictures and check set st.clue by hand. Picture out/d2-vigil-rv3/s5/vigil.png: 'no clue (st.clue 0)' has no halo, 'clue bright' has.",
 "fix":"Leave 'clue' out of st0() (or make it None); the row's st key stays. LESSONS 101 and 106 say the key belongs to the panel engine. Own check: a new lantern whose panel was never opened; D.state(hive, dev)['st']['clue'] must hold the lock's pattern."},
{"kind":"minor","problem":"The net over her shoulders (client finding 7, point 1) is not there to see. The three threads that should fan over each shoulder's cap, and the two collar pads they start from, lie inside the sleeve; what shows is three loose ends beginning in the middle of the upper arm. The ties round the arm end in the air in front of and behind the sleeve. The report says 'fine net with pads'.",
 "evidence":"kind_vigil.js cut(): the threads and collar pads start at y c = 0.9, x 0.15 aw, but the sleeve box reaches up to y 1.5 (person.js: centre 1.5 - upperArm/2). reverify2/net.py: 71 to 79 % of each shoulder thread is inside the box. Pictures out/d2-vigil-rv3/s5/vigil.png 'net shoulder slim side', 'net sleeve broad behind arm'; s3/vigil.png 'net calm night'.",
 "fix":"Start the pads on the sleeve's top (y about 1.5 + 0.1), run each thread over the top edge to the outer face in two pieces, let the six rising threads end at those pads, and end the ties on the sleeve's front and back faces (z +/- armD/2) in a pad or wrapped round. Look at it from the side at 1.67 slim and 1.92 broad."},
{"kind":"minor","problem":"New with the repair: exposure() now drops the eye part by the clock (hooded_to(dev) > now) instead of by the hood's state. If the player's hood reaches its hour while he holds another button, the shared harm check sees her eye load rise 'because of' that button. The verb does no harm, but controls_fuzz now goes red on this kind with some seeds.",
 "evidence":"FUZZ_N=100 FUZZ_SEED=2468 test_hollow_controls_fuzz.py --kinds vigil, branch and merged: FAIL \"I-MS: vigil 'junction' ... eye rose 0 -> 0.075\". reverify2/fuzz_probe.py: clock 5113.41 before, 5115.41 after the 2 s hold, hood ends at 5114.1. The same walk with dev_vigil.py of 5932d9ae (before the repair) passes.",
 "fix":"Count the player's hood in exposure() as down for as long as proc.hood_t is set; work() clears it on the machine's own beat, never inside a verb. Or do not let the hood lower the exposure at all. Own check: hood, wait until 1 s before its end, hold 'junction', and compare exposure before and after."}],
"checked_ok":[
"S1: loop, wait or service, loop again; also junction only, caught but unsealed, an empty lantern, far away, a change of occupant",
"S2: energy near and far within 0.003 at three start energies, with and without perch and vent, in 1 s and 5 s steps and mixed; the forecast is within 4 s of the real dark hour at five times of day, into the night too",
"S3: a penned captive, a shown one and one set down with an order are not reported; a loose one is; loosed and penned again it follows",
"S4: light right after one step of 5, 60 or 390 s, and in the per-kind runner",
"S5: dark told once and logged once in 60 of 60 random orders of tick and work, by eyes and by energy",
"S6, S7: no water while she is unconscious; asleep, eased and stopped have their own words, rel 3, and come back; a blinded relay stays blind",
"S8: every field of her record with nine kinds of junk heals (one combination, see notes, reports one error first)",
"C1: gd +1 is drawn to her right, gd -1 to her left (close pictures)",
"C2, C3: check_fit.py 0 failures, 10 modes, 5 heights, all outfits; broad and skirt pictures read, free-standing and in a niche",
"C5, C6: lids come down for the hive's rest and lift; irises stay inside their lids after 20 s",
"C7 apart from the net: a real spine, scuted hood, lidded eyes, scale shade; empty, stopped, broken, shaded, open and four moods read apart",
"C8: the panel picture shows 11.0, Sending. C9: the gland stands at the water point",
"Content: all pictures read; everybody clothed, adult, dry, neutral; rigid clear glass; no boundary breach found",
"All 27 commits signed and with both attribution lines; owncheck CLEAN, 7 files"],
"tests":[
{"name":"test_hollow_kind --kind vigil, seeds 3, 808, 60606, branch and merged; day's seed merged with 90af7d5a","result":"PASS"},
{"name":"test_hollow_kind --kind vigil --world (merged with 90af7d5a, 4 runs)","result":"FAIL 1 line each run: 'worse in hunger, thirst, energy' after release. Judged the suite's: its mark is taken before the 1 s hold; 1.15 clock s of ordinary living, same rate before and after (measured). Cradle on factory-next passes"},
{"name":"registry, chores, safety, panel, panel_kind, economy","result":"PASS merged. On the branch alone FAIL (1, 1, 5, 3, 2, 1). The panel's CPU limit failed on the branch only, under load; not rerun in the timed lane"},
{"name":"words, lines, devices, standins, saves, creative, minds2, captive_mind, check_mind, shaders, people --no-browser","result":"PASS on both trees"},
{"name":"plan_msg","result":"FAIL 1 merged with 90af7d5a: it uses the vigil as 'a kind with no device'. factory-next itself passes"},
{"name":"factory_client","result":"Branch FAIL 1 (HOLD_KINDS). Merged with 90af7d5a it crashes: NameError 'ONLY'; the same crash on factory-next with --kind lung"},
{"name":"controls_fuzz --kinds vigil, FUZZ_N 100, seed 2468","result":"FAIL 2 on both trees: finding 3, and the suite's own economy._fail"},
{"name":"check_fit.py (merged)","result":"PASS"},
{"name":"devices gallery --sheets all, own state sheets","result":"rc 0; vigil sheet, panel and three of my four full state sheets read; the niche sheet read is the stopped verifier's"}],
"notes":"16 of 17 findings hold up as fixed at the root apart from the net in client finding 7; client finding 4 is not. All three fixes are small. No test was found weakened, but the client pictures and check for the clue set st.clue by hand, which hid finding 1. Notes that need no repair: a saved record with say true and dark null reports one TypeError and then heals; proc.lt with an absurd finite value (1e99) stays; a player who opens the glass after her light went out sees it stand open 15 to 18 s instead of 40, as before the repair. The branch lacks today's factory-next; the merge has no conflicts. For the suites' owners: factory_client (ONLY undefined), plan_msg (vigil as deviceless kind), controls_fuzz (economy._fail), the world mode's release mark on kinds whose 'free' is a hold. Not run: a played browser session, castes2, floor2, balance, check_pose, clip timing of frame(). Probes: runs/d2-vigil/reverify2/; pictures: out/d2-vigil-rv3/. My two worktrees are removed; the stopped verifier's .claude/worktrees/rv2m-d2-vigil is still there. Nothing was committed."}
v["notes"]=v["notes"].replace("16 of 17 findings hold up as fixed at the root apart from the net in client finding 7; client finding 4 is not.","Of 17 findings 15 are fixed at the root; client finding 4 is not, and client finding 7 is except for the net.").replace("check_pose, clip timing of frame()","check_pose, the timing of frame()")
R='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-vigil/'
json.dump(v,open(R+'reverdict.json','w'),indent=1,ensure_ascii=False)
m="# Re-verdict 1: WP-D2.6 vigil (fp/d2-vigil 625d1895): "+v["verdict"]+"\n\n"
for i,f in enumerate(v["findings"],1): m+="## %d. %s\n%s\n\nEvidence: %s\n\nFix: %s\n\n"%(i,f["kind"],f["problem"],f["evidence"],f["fix"])
m+="## Checked, right\n"+"".join("- %s\n"%x for x in v["checked_ok"])+"\n## Runs\n"+"".join("- %s: %s\n"%(t["name"],t["result"]) for t in v["tests"])+"\n## Notes\n"+v["notes"]+"\n"
open(R+'reverdict.md','w').write(m)
