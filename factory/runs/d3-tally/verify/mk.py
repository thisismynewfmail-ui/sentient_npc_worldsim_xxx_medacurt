import json
D="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-tally/"
f=lambda k,p,e,x:{"kind":k,"problem":p,"evidence":e,"fix":x}
o={"verdict":"FAIL","findings":[
f("bug","Creative mode (F-6): when the hidden player frees a banded woman, the drum raises the missing alarm for her later and tells the hive's minds. selection.md's tally output says on_alarm('missing') is silent for the creative player, and manager.on_freed raises nothing for a hidden player.",
 "dev_tally.py:507-524: _quiet calls _missing with by=None, so AL.hidden() is always False. verify/probe.py P1 (creative): alarm 0.2 -> 0.25 after 70 s, minds told ('missing','w0',None,[9.5,40.5,63.5]). Real session, verify/world2.py seed 5: freed by the hidden player raised nothing; a game day later ('missing',0.05,None,'n1007',True). The package's own creative check only covers a band in the pack.",
 "Do not raise, or tell minds, for a vial whose band came off by a hidden player's act; at the least, let _missing dim the glass and stay silent while player_hidden(H.s). Add a check to tests/kinds/tally.py that sets player.gamemode='creative', frees her and waits past DIM_IN."),
f("bug","Creative mode (F-6): a blank band dropped by the hidden player sends the hive's people to it.",
 "dev_tally.py:454 and 463: _send calls AM.on_alarm(H, hive, why, None, None, pos) with by=None although _strays knows `by`. probe.py P2 (creative, thrown_by = the player): on_alarm ('stray',None,None,[49.5,46.0,59.5]) after 40 s. P2b: thrown_by is not saved by entities.to_json, so after a reload the find raises 'missing' +0.1 as well (thrown_by None simulated on the stand-in).",
 "Pass `by` through _found to _send, and give neither the call nor the find alarm while the player is hidden, so that a reload does not matter. Add both as checks."),
f("bug","A band carried in the player's pack hides a lost woman's vial for good: no Keeper is ever sent and the decoy never ends. The code's comment, the docs page and 'the decoy works once' say otherwise.",
 "dev_tally.py:443-444: _found returns False for ent None before `calls` is counted, though the comment says 'they come to the place and see the player'. docs/hollow-kinds/tally.md: a band 'lying in a hall, or carried through one' ... 'After 40 seconds of somebody loose the Keepers are sent to look'. probe.py P4: 3 game days carried in survival with a Keeper half a block away: nobody told, dim False, colour green/well.",
 "Count `calls` and send Keepers for a carried band too (survival only), and end the decoy when a Keeper reaches the carrier (missing, no last place, fooled=True; the band stays in the pack). Test it."),
f("bug","A lone band lights the vial of a woman who has died after she left the captives' list: she reads green and well, and the find then raises 'missing' for her. The docs say 'When she dies her vial is emptied and nobody is sought'.",
 "work() runs _strays before _quiet; _strays does not test alive, and _quiet skips every band in `read`, so its removal of the dead is never reached. probe.py P3: record still {'col':0,'why':'well','dim':False,'stray':'e1'} 100 s after index alive=False.",
 "Drop records whose nid is gone or not alive before _strays (or exclude them from `lost`). Add a check with a band on the floor."),
f("bug","The per-kind runner on the current head of fp/wp31r (7f61f73) fails for tally, so definition of done line 2 does not hold with live=True. The builder's 51 ok came from an earlier runner; this file was not brought up to the later one.",
 "test_hollow_kind.py --kind tally: 59 ok, 3 failed: U5 'fx hollow_missing is named in its module and never sent in 0 scenes'; U6 'dim (sabotage) is declared and offered in no state'; U6 'silence (sabotage) is declared and offered in no state'. Log runs/d3-tally-v/logs/101713_24233_test_hollow_kind.log. Both verbs do work through real hdev_find / hdev_act messages (probe.py P6), so this is missing reach, not a dead verb.",
 "Add REACH entries to tests/kinds/tally.py for 'verb:dim', 'verb:silence' and the fx hollow_missing (a banded held woman, a banded loose one, an open find page), as tests/kinds/__init__.py describes. If the runner cannot open a find page, record that in needs.md for wp31r."),
f("minor","The 'sight.tally' lines and thoughts can never be spoken, and needs.md does not say so. design.md counts them as a woman's first sight of the drum.",
 "ambient.py:188 (update) lists a sight only when any(dev['occ']); the fixture's occ is []. verify/sight.py, with a held woman in tally_room: sights [{},{},{}]; only a faked occupant gave {'tally_room':['tally']}. The memory text there, 'what %(noun)s does to the women held in it', would also be wrong for a fixture.",
 "File a needs.md request for ambient.py (a fixture counts as a sight when it is on, with its own memory text) and state in the report that the lines are unreachable until then."),
f("minor","Junk values in a save make the drum's beat raise every time instead of healing.",
 "probe.py P5: tray {'census':'x'}, None or NaN gives TypeError in _bud (line 344-345: f_(..., None) returns None); tray, st or proc None gives errors in work; a census row with an unhashable nid or why gives TypeError in _quiet/rounds/vals; a blank name gives IndexError in vals (line 610, also the split()[0] at 522).",
 "Fall back to a number in _bud, replace non-dict tray/st/proc, drop census rows whose nid or why is not a string, and take the first name safely."),
],
"checked_ok":[
"All 6 commits signed; attribution lines present; no .pyc; owncheck CLEAN (7 files, the listed ones)",
"Verbs through the real messages: dim only for a held woman, silence only for one not held; junk arguments, queries, modes and pages refused; dim +0.05 at her place by the player; tangle and bands do what they say",
"Creative mode: dim, tangle and silence raise no alarm and leave no sabotage record; a band in a hidden player's pack is not read",
"Tangle survives a JSON round trip of the hive record, holds the quiet time and thaws without a burst; bud closed form 1 x 1200 s = 1200 x 1 s",
"88 bands: 1.0 ms a beat, 0.12 ms for the panel values",
"Rounds ask the Cantor only for 'replaced' (remembered for its next decision); hive levers refuse the player",
"Content boundaries: every server string, line, log and docs text read; nothing found. It holds nobody and writes no body field"],
"tests":[{"name":n,"result":r} for n,r in [
("test_hollow_kind --kind tally (fp/wp31r 7f61f73 overlay)","FAIL: 3 (see findings); its own checks pass on the default seed and six more"),
("test_hollow_words, lines, economy, chores, minds2; panel --unit; captive_mind --no-world","pass"),
("test_hollow_castes2 --kind tally --unit (fp/wp23 overlay)","pass; its world section not run"),
("test_hollow_creative, test_hollow_saves (heavy)","pass; neither covers the two creative findings"),
("test_hollow_registry","FAIL: 11; 10 also fail on factory-next, 'live_kinds(): the 14' is new with any live kind, as the builder reported"),
("test_hollow_controls_fuzz --kinds tally, FUZZ_SEED 11 and 90210","FAIL: the same 3 as factory-next with berth; S4 (I-CARE) therefore did not run for tally"),
("test_hollow_safety --unit","FAIL: 2, the same two checks as on factory-next (the second one's list now also names tally's own verbs). The builder did not report this suite"),
("test_hollow_cantor2, timed","FAIL: timing only, on the branch (A12 3.32 and 3.03 ms) and on factory-next (4.01 and 3.53 ms); no regression shown"),
("builder's world scene, seed 5","pass, no error logged"),
("verify/probe.py, sight.py, world2.py (seed 5)","the evidence for the findings; no error logged by the game")]],
"notes":"Not run: test_hollow_kind --world (the runner has no such option yet), floor2, the client and picture suites (the other verifier's). Not probed in a real session: tangle, dim, silence and the carried band; those were driven on the stand-in hive. Outside this package: manager.escaped raises the hive's alarm by 0.2 even when a hidden player freed her (seen in world2.py). Amber rounds are only called and logged; no code outside dev_tally.py on factory-next, fp/wp23 or fp/wp30 reads rounds() yet, so the Keepers' part of 'rounds from the census' waits on another package. live=True should wait for the fixes."}

json.dump(o,open(D+"verdict_server.json","w"),indent=1)
m=["# WP-D3.2 tally: server-side verdict: FAIL",""]
for i,x in enumerate(o["findings"],1): m+=["%d. **%s** %s"%(i,x["kind"],x["problem"]),"   - Evidence: "+x["evidence"],"   - Fix: "+x["fix"],""]
m+=["## Checked and right"]+["- "+x for x in o["checked_ok"]]+["","## Tests"]+["- %s: %s"%(t["name"],t["result"]) for t in o["tests"]]+["","## Notes",o["notes"],""]
open(D+"verdict_server.md","w").write("\n".join(m))
