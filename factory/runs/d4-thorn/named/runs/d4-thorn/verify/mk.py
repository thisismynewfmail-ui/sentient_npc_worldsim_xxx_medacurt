import json,sys
D=sys.argv[1]
f=lambda k,p,e,x:dict(kind=k,problem=p,evidence=e,fix=x)
v=dict(verdict="FAIL",findings=[
f("bug","The last charge in the thorns never becomes a dose when the visit is stepped finely (always in the world): one town dust gives 3 doses, not 4, and near differs from far.",
 "dev_thorn.py step(): the word 'branch' takes the charge (ch 1 -> 0) at w = SEAT_S; the next step's gate() wants ch >= 1, so sp = 0 for the last DOWN_S and the boughs stop half-way. verify/p8.py, ch = 4, four women: dosed True, True, True, False; the panel says 'The boughs strain at something and stay high.' verify/p1.py, ch = 1, 300 s out of the world: 300 steps -> no dose, 7 steps -> no dose, 1 step -> a dose. She is then kept 1.5 gh for nothing (unless a refill lands in between) and st.dose has already counted.",
 "Once w >= SEAT_S the charge is in the glass: gate the descent on running and not latched only, not on ch (gate() per phase, or a flag in the visit). The same rule in vals ('coming', 'boughs', _word, _curves). Decide what `drain` does to a charge already on its way (it stops it today; keep that explicit). Add a near/far check that starts with ch = 1."),
f("bug","A second press of one course leaves her titre whole: the page's 'leaves her 0.35 of her titre' holds only for the first press.",
 "_dosed() sets d['kt'] at the booster after a press; the next press writes d['k'] but leaves the old kt, and titre_of() then restores k to 1 (now - kt >= 72 gh). verify/p1.py part B: titre 0.9 before, 0.894 after a whole press (k 0.1225, kt still set, load 2.7). Also k0 is the raw stored k (0.35), not what had grown back, so k falls to 0.1225. tests/kinds/thorn.py _press covers a first press only.",
 "When a press begins drawing, take k0 = the effective k now (what titre_of multiplies by) and drop kt; add a check: dose, press, booster, press -> titre about 0.35 of what it was."),
f("bug","`skip` can cost her the press at peak and send her to the tree for nothing: the gate counts from med.dose.t, which skip rewrites; the visit and the Cantor's plan go by med.dose.peak.",
 "do_skip sets d['t'] = now for a woman with doses; ROW entry's press branches ask med.dose.h 108..132 / 60..84. verify/p2.py over records with a legal skip: 367 mismatches of entry against visit_of, against 0 without a skip. E.g. n = 1, 108 h after the dose, skipped now: visit_of = 'press', _plan_thorn asks for her (peak +-12 gh), entry refuses. Other way: n = 2, 262 h after the dose, skipped 60 h ago: entry lets her in, the visit is 'rest' (1 gh for nothing). By the record functions, not run through a whole Cantor day.",
 "Keep the last dose's time apart from the course's wait (e.g. d['wait'] / 'skip' read by the 72 h rule and `due`), or gate the press on the peak itself; run the entry/visit_of agreement grid as an own check, with skips."),
f("minor","'Fan the canopy' during a press, or before the thorns come, is never used up: the leaves beat on and the verb stays refused ('The canopy fans.').",
 "advance() calls _burn only after the prick or in the rest branch. verify/p3.py: fan at 20 s of a press, 110 s later air is still 0.5, st.fan 1.0, fan 'not offered'; before the prick the same (0.5 after 40 s).",
 "Let air and sap run down in every mode, for the time that passes."),
f("minor","Eased by the vital floor, her fever is not 'brought down' while the dose still drives it: it creeps up.",
 "ease() adds a gall but leaves py: verify/p7.py calls ease every second from 37.22 C: 37.35 at 2.5 gh, falling only when py runs out at about 3 gh. The docstring says 'the fever she has is brought down'. Bounded far under 38.5.",
 "In quiet(), end the climb too (lag = py = 0) when she is failing; or correct the words."),
f("minor","The page contradicts the machine: 'Nothing crosses her body, and nothing touches her but the chair, the two thorns and the line'.",
 "kind_thorn.js:232 'what lies on her: a tendon over each wrist, and the line'; PERSONA: 'two soft tendons lie across your wrists'. Also THOUGHTS thorn.despair: 'The leaves are the only thing that's touched my face in days.'",
 "Name the two wrist tendons on the page (and in the row's touches if they press); let the leaves' air, not the leaves, touch her face."),
f("minor","A line leans on sowing her: decisions.md 1 says never to reach for reproductive vocabulary for the 'farm'.",
 "klines/thorn.py:51 (thorn.despair): 'So I'm a field now. They sow me and come back in five days.' The word suite does not catch it (rc 0). An agricultural image, so a judgement call.",
 "Reword, e.g. 'So I'm a shelf they stocked. They come back in five days to look at me.'"),
f("minor","Two shared suites turn red with the Thorn and are not in the report or needs.md: test_hollow_chores.py (3) and test_hollow_creative.py (1). Both rc 0 on edca05be.",
 "chores section K: 'thorn put/round guide' is not watched, 30 rows named; the suite assumes no kind has a service table, the Thorn has the handbook's `_: ['tend', p]`. creative I-ALARM: its driver presses `free` at once, the Thorn's line must come out first ('thorn drain: free ok False'). Both read as the suites' own assumptions, but the rule behind the first (a guiding job without a row is watched) is decisions.md's of Dec 19: the coordinator should say whether `_` counts as a row.",
 "Route both in needs.md; the creative driver should walk the release sequence. If `_` is no row for a guiding job, that repair is the hub's or an explicit row's."),
f("minor","The row is live = True while definition-of-done items 1, 3 and 6 are red; item 4 and --world have not run.",
 "registry rc 1 with it, rc 0 on edca05be ('kindspec in a clean interpreter ...': kindspec.py:958 imports life.mind); the Cantor's 'purity' the same; test_hollow_panel_kind.py 5-6 FAIL (4 'never offered', the glyph key, the values budget on a loaded machine).",
 "Not the Thorn's code: get the kindspec import and the panel suite's REACH repaired first, or merge with live = False, then rerun."),
],
checked_ok=["owncheck CLEAN (7 files); all 20 first-parent commits signed; factory-next still at edca05be, already merged",
"every line of the row, dev_thorn.py, klines, own checks and page read; client files only searched, not reviewed (the other lens)",
"the fever: tops 38.24-38.30 C watched, jammed at 60 s, and at 60x; gone inside the visit; own checks' ways out (F-B) green",
"no water eaten, no mist, no sweat in the row or module; prick in the upper arms through the sleeve, the line in the forearm",
"entry agrees with visit_of on every record without a skip, pressed or not (p2)",
"jammed in mid-press: the 60 ml stay hers, return, withdraw and free work, plasma falls back (p3)",
"about 5,200 junk or random verb calls: no error from the game (174 TypeErrors for a list as a verb came from the test wrapper's own lookup, before the server), never over 38.5 C",
"a dial only goes down; no player verb found that starts a dose or a press or raises the fever"],
tests=[dict(name=a,result=b) for a,b in (
("test_hollow_kind.py --kind thorn, FUZZ_SEED 11, 222, 3333","PASS, rc 0 each"),
("test_hollow_registry.py","FAIL 1 (clean import); base rc 0"),
("test_hollow_panel_kind.py --kind thorn","FAIL 6 light, again red timed: gall, skip, vials, flood never offered; glyph pressed when not offered; values over 0.3 ms (machine 0.643 ms light; held 0.314 ms timed, load 18; base frame 0.108, cradle 0.065)"),
("test_hollow_controls_fuzz.py --kinds thorn, PYTHONHASHSEED 0 and 5","FAIL 1 each: economy._fail missing; the same on base with --kinds frame"),
("test_hollow_minds2.py --kind thorn, lines, captive_mind --no-world, words, saves","PASS, rc 0 each"),
("test_hollow_cantor2.py --kind thorn","FAIL 4: A12 x2 and run time also on base; purity only here"),
("test_hollow_economy.py","FAIL 1, its run time; the same on base"),
("test_hollow_background.py","FAIL 12; 11 of them on base too; the one more is a CPU-time limit (B6, remote tier) on the loaded machine, not rerun timed"),
("test_hollow_logistics.py","FAIL 5; the same 5 on base"),
("test_hollow_creative.py","FAIL 1; base rc 0"),
("test_hollow_chores.py","FAIL 3; base rc 0"),
("own probes p1-p8 (runs/d4-thorn/verify)","found the first five findings"))],
notes="Three server bugs to repair: the lost last charge, the second press, and skip against the press. The kind runner is green because its scenes start with two charges and press once. Not run: --world (the runner stops at the argument by the builder's report; not retried), floor2 (no such suite), castes2 (only on fp/wp23), a whole-hive Cantor run of the skip case. The suites ran on a machine at load 17-20, so timing failures are weak evidence. The needs.md claims about kindspec.py and economy._fail were confirmed; widgets.js was not checked (client lens).")
json.dump(v,open(D+"/verdict_server.json","w"),indent=1)
o=["# d4-thorn, server and mind: "+v["verdict"],"",v["notes"],"","## Findings"]
for i,x in enumerate(v["findings"],1): o+=["","%d. **%s**: %s"%(i,x["kind"],x["problem"]),"   - Evidence: "+x["evidence"],"   - Fix: "+x["fix"]]
o+=["","## Checked and right"]+["- "+c for c in v["checked_ok"]]+["","## Tests"]+["- %s: %s"%(t["name"],t["result"]) for t in v["tests"]]
open(D+"/verdict_server.md","w").write("\n".join(o)+"\n")
print(json.dumps(v))
