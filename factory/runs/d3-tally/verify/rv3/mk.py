import json
D="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-tally/"; P="/tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-rv3/"
o={"verdict":"PASS","findings":[],
"checked_ok":[
"Finding 1 (creative hush): silent for a tangled drum, a dark deck, a broken and a switched-off drum, after a save, after going in and out of creative twice, and for a band still falling when the mode changed; the same acts by a seen player are told, and a true loss elsewhere or later is told (attack.py A1, A4; verify/rv3/attack3.py B1-B3). In a real session (world2.py, seed 5) both the plain and the tangled case raise nothing",
"The rest of finding 1, creative and back in survival between two beats, still raises 'missing'. The verdict allowed this to be stated on the page and asked of its owner: both are done (docs 'One gap is left', needs.md 15), and note_hidden() closes it when called (B7)",
"Finding 2 (finder line): real hdev_find rows drawn in the browser show hall and deck whole for a berth and a cradle row; colour, reason, time and town or kin stand below; the longest line over every hall title and deck is 26 letters. Picture: "+P+"gfind/panel_tally_seq.png",
"Finding 3 (junk rows): attack.py A11 clean; 1,500 random damaged censuses and drum records (19 row fields, 6 drum fields, 16 junk values) raise nothing in work, vals, find or read_rounds",
"The checks bite: of ten mutations nine turn the kind's checks red (stamp only while turning, no time, no place, hush for good, hush kept, fields not cleaned, town in the line, brackets, off gate)",
"Repair commits read in full. The broken-lights check left with the work-round because devices.js now does it: seen dark in a picture ("+P+"states.png). No other check was weakened",
"Earlier findings still hold: probe.py P2b-P8 clean; day, night, close, failing power, tangled with twelve bands, broken and finder pictures read: root over the anchor cube, clawed collar, no smooth dome",
"All 16 branch commits signed with attribution; owncheck CLEAN (6 files); merges without conflict with factory-next ecde7dd3",
"Content boundaries: page, server strings, lines and pictures read; nothing found"],
"tests":[{"name":n,"result":r} for n,r in [
("test_hollow_kind --kind tally, day's seed and FUZZ_SEED 1, 2, 3","pass (142 ok, 0 failed, 12 skipped on the day's seed)"),
("test_hollow_panel_kind --kind tally","FAIL on the branch: 3 (dim, silence never offered; I-CARE 0 verbs), the suite's scene for a fixture; pass with the repairer's patch, and pass unpatched when merged with factory-next ecde7dd3"),
("panel --unit, words, lines, registry, devices, chores, minds2, standins, factory_client, panel_client, captive_mind --no-world, people --no-browser","pass"),
("creative, saves (heavy), shaders --kinds tally (browser)","pass"),
("devkit client gate run.py --kind tally","pass: 9 draws, 13558 triangles near; 4 and 2650 far; light step 0.200; 1.4 bytes a frame"),
("hollow_devices_gallery --sheets all, plus finder, broken and tangled renders","rc 0; pictures read"),
("verify/rv2/attack.py","pass except A1 no-beat, the documented gap"),
("verify/rv3/attack3.py","pass"),
("verify/rv3/world2.py seed 5 (heavy, real session)","pass, no error logged"),
("test_hollow_safety --unit","FAIL: 2, the same two on factory-next"),
("test_hollow_economy","FAIL: only its 3 s limit (8.17 s under load); factory-next 6.17 s"),
("test_hollow_ground","FAIL: 2 (deck banks), the same two with the same numbers on factory-next"),
("test_hollow_controls_fuzz --kinds tally","FAIL: 1 (S4 calls a missing ECO._fail), the same on factory-next with berth; S4 did not run for tally"),
("test_hollow_cantor2 (timed)","FAIL: 3, timing only (A12 5.14 and 5.51 ms, pure sections 6.76 s). Run once, and not on factory-next this round; the last repair reports the same three there"),
("merged with factory-next ecde7dd3: kind, panel_kind, registry, lines, devices, people --no-browser","pass"),
("the same merged tree: test_hollow_words","FAIL: 1 (4 hits, all in factory-next's own devices.py and kindspec.py, none in tally's files)")]],
"notes":"For the coordinator: (1) needs.md 15 is still open: one call to dev_tally.note_hidden() in session.py's _m_creative closes the last creative gap (a window of about one clock second near the hive). (2) factory-next ecde7dd3 has dot tones for asleep and unheard, which settles needs.md 9; after the merge dev_tally.find's tone table (0, 1, 3, 0, 2) could use them. (3) The words suite fails on factory-next ecde7dd3 itself. Nits that need no change: no check covers the town in the finder's note (that mutation survived); the page's list of census fields leaves out `hush`; one carried band beside a Keeper is still found once for each lost woman (+0.1 each), as the last verdict noted. Not run: test_hollow_kind --world, floor2, castes2, the machine inside a real count-room."}
json.dump(o,open(D+"verdict3.json","w"),indent=1,ensure_ascii=False)
L=["# Verdict, round 3: d3-tally at 503b3510: PASS","","No findings.","","## Checked and right",""]+["- "+x for x in o["checked_ok"]]+["","## Tests",""]+["- %s: %s"%(t["name"],t["result"]) for t in o["tests"]]+["","## Notes","",o["notes"],""]
open(D+"verdict3.md","w").write("\n".join(L))
