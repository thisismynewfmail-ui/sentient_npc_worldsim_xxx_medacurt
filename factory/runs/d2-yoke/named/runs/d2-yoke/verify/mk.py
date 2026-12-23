import json
S="sentient/hollow/dev_yoke.py"
F=[
("bug","An unconscious woman goes on working the beam, and the panel says she is 'lifting'. Both can be out cold and the beam still pumps at full stroke and strains them.",
 "verify/p7.py, p11.py: sedation .95 gives consciousness 0.24, unconscious True, no floor ease; _going = (1.0, ''). Two unconscious women for one game hour: water 5.60, strain +0.050 each. With the mind on, her mode is 'limp' while vals.who reads 'lifting' and st.sr is 9.9. Kind.tick (%s) never reads body.unconscious or body.collapsed; dev_dynamo.py:73,86 does."%S,
 "In tick, record on her place whether she is unconscious or collapsed; let _going stand level for both then (no strain, no water), with its own WHY text ('one of them has fainted') and vals.who 'out cold'. on_enter and _far must clear or keep it knowingly. Add a check in tests/kinds/yoke.py."),
("boundary","The care verb 'Draw water for her' pours a drink into an unconscious woman. LESSONS 120 forbids this: care verbs ask whether she can take it.",
 "verify/p5.py, p7.py: at consciousness 0.10 and 0.24, act('drink') is ok: 'She drinks it all, and looks along the beam.' Thirst 0.4 -> 0.0 while unconscious. do_drink and the verb's `when` test only that somebody is there.",
 "Offer it only to a conscious woman (Verb.when with a reason such as 'She cannot drink now.') and refuse again in do_drink. Add a check."),
("boundary","A thought in yoke.joined raises the idea of a child being yoked in the machine. Adults only (boundary 3); LESSONS 75 had the 'like children' line of sight.lavage changed for the same reason. The mind gate scans only sight, WORDS and PAINS for these words, so it does not catch it.",
 "sentient/hollow/klines/yoke.py:117: 'Please be strong. Please don't be a child.' It is the only such text in klines/.",
 "Replace it with one that names no child, e.g. 'Please be strong. Please be stubborn.'"),
("bug","Out of the world the beam does not stand level when one woman's session is over: the other lifts on with a partner who no longer works, and the water flows. The page, the module's docstring and the in-world behaviour all say it stands level ('eased or past her session', 'Nobody ever carries it alone').",
 "verify/p1.py: A's session ends after 2 h of 6, a move pending: A's strain +0.090, B's +0.270, _going (0.9025, ''), economy.made water 5.05 an hour. verify/p11.py through the beat, 20 s after A's end with nobody to move her: out of the world B +0.0180 strain and 2.02 water; in the world B +0.0000 and _going 'worn'. _far sets p['ease'] = False and nothing reads taken.end_t.",
 "Keep each far woman's end_t on her place (from the index mirror's taken.end_t, in _far) and cut the work there as _wear_t does: _going returns level from min(end_t) on, _worked clips hi to it. Test near = far, and one step = many, with two different end times."),
("bug","Easing the bias breaks near = far: out of the world the beam locks as 'worn' too early, because _wear_t uses the full energy cost whatever the bias, while tick and catch_up charge ENERGY_H x bias.",
 "verify/p7.py: both women at energy 0.72, bias eased to 0.4, 7.5 game hours. In the world: water 29.40, strain 0.150, still rocking, energy 0.123. Out of it: water 20.60, strain 0.102, 'worn'. 30 % less water.",
 "_wear_t: divide by LIVE_H + ENERGY_H * self._bias(dev) (and count the bias as it was, if it can change while she is far). Test with the dial at its limit."),
("bug","The energy shown and used for a woman out of the world is frozen at what it was when she left. The panel shows a spent woman as fresh, and her partner's mind reads the same number, so nobody carries for her.",
 "verify/p7.py: partner out for 6 game hours. The 'At the bars' row says en 95 %, ptired reads 0.05; brought back, her real energy is 0.301. vals() and feel() read look(dev, i)['en'], which bg never moves.",
 "One helper that gives a far woman's energy now (en less LIVE_H x hours since et, less ENERGY_H x w, floored as catch_up does), read by vals, feel and _wear_t."),
("bug","Two panel readings are made up. 'Hands and forearms' always shows all four bones sound. 'If every beam stood still' is a fixed slope of 0.04 an hour whatever the hive drinks. The coordinator's notes ask for 'every reading true'.",
 "verify/p9.py: with l_forearm frac True, vals.bones.l_forearm is still {knit: 1.0} (dev_yoke.py:456 is a constant). verify/p10.py: beam fouled, 6 game hours: the line stands at 1.00, 0.96 and 0.88 with 0, 20 and 60 captives; the curve says 0.76 every time (dev_yoke.py:465).",
 "Bones: read body.parts (frac -> not knit), nothing when she is out of the world, or drop the widget. Curve: the slope from the hive's real use (the ledger's drinking and process draw over the cap), or drop the widget."),
("minor","Junk in the saved proc or st does not heal: the kind raises at every beat for good. LESSONS 74: 'junk in a save must heal, not raise every beat'.",
 "verify/p4.py, 65 clock seconds: proc None, 5, 'x' or []: 195-198 errors; proc.s None, 5, 'ab', [None, None] or [5]: 190-195; proc.s [{'nid': 'w0'}] (keys missing): 65, KeyError 'ch'; proc.defy 5: 73, from vals; st None: 65. proc {} or st {} heal.",
 "In place(): make proc a dict and s a list of two dicts when they are not, and fill missing keys from FRESH. Guard defy with isinstance in vals and _words, and st in _beam."),
("minor","A despair line does not fit the people {kin} can name. captive_mind._kin gives her spouse first, then children, parents, siblings, a friend.",
 "klines/yoke.py:52: '{kin} fetches her own water now. She's too small for the rope.' With a husband or a mother as kin it is wrong (gender, 'too small').",
 "Reword without gender or size, e.g. '{kin} is at our well now, one bucket at a time. I'd know that rope blind.'"),
("minor","When the vital floor eases a woman (blood loss, for example) the panel says she is 'worn out'. LESSONS 111 asks for 'sparing her'.",
 "verify/p5.py: blood_loss 0.36, ah.ease 'blood': 'The beam stands level: one of them is worn out.' The telemetry log uses the same words.",
 "Give ease its own reason in _going and WHY, e.g. 'eased' -> 'it is sparing one of them'."),
("minor","The kind's page leaves out parts that the package template (plan 2.0) asks for.",
 "docs/hollow-kinds/yoke.md contains none of the words chore, event, sound or boundary: no chores, no event words, no line keys, no fx and sounds, no boundary notes.",
 "Add those sections: restart and the generic service jobs with their points, the seven events, the line keys, what is heard, and the boundary notes that apply."),
]
ok=[
"Ownership: owncheck CLEAN, exactly the seven files. All 20 commits carry a gpgsig header (cryptographic validity not checked: no allowed-signers file here).",
"Merges without conflict into factory-next 4d83f02a. Every suite was run on the branch; most also on that scratch merge.",
"The one rule: carry x1.5 / x0.5 with no more water, one rest or refusal halves, both level; water 8 x (0.7+0.3 bond) x (0.7+0.3 tone) (the kind's own checks pass).",
"The same strain in 1, 4 and 400 steps out of the world; one woman in and one out agree within 2 %. With the dial at 1, near and far energy after 6 h: 0.289 and 0.316.",
"A JSON round trip of the device mid-session, with the step cache cleared: identical strain, energy and water.",
"Junk panel messages (26 verbs x 19 arguments x 8 places on every tab, NaN, wrong types and phases; sent in one burst, so the rate limit may have refused some): none accepted, no error raised.",
"The player cannot restart the machine. While one woman is worn, foul, latch, miscount, lamp, scale, true and sigil raise nobody's strain.",
"Leaving by panel, freed, rescued, transfer, broken, floor, bound and record: the other never lifts alone. A dark deck lets nobody go, since the row draws no power.",
"Creative mode: foul, latch, miscount, lamp, scale, free, both, sigil and both governor verbs raise no alarm (survival: free 0.35, both 0.45).",
"Defiance through the real beat: parted after a game hour, noted both ways, both hear 'parted'.",
"The mind over 12 eight-hour shifts (4 seeds, 3 pairs): the working modes all occur, bonded pairs carry more and lift more water, angry pairs refuse more.",
"Every server string, line, thought, log and the page read. Apart from the findings: nothing sexual or reproductive, nobody undressed, no lasting harm, no model names.",
"cantor2 'defy_with: no rest kind is gentler than yoke' is wave order, now PROVED: with the Somnarium's live row from 12ebefc5 laid over the scratch merge, that check is ok.",
]
T=[
("test_hollow_kind --kind yoke (default seed on branch and merge; seeds 1, 2, 3 on the merge)","RED: 3 failures each time: U-E water, U-E heat, U6 miscount. They come from what the runner assumes (rates per place, no ledger entries). Because U-E is red, the runner's DIM/SHED and stops checks on output are not exercised for this kind."),
("test_hollow_registry","branch PASS; merged with 4d83f02a RED: 'kindspec in a clean interpreter loads nothing but its rows'. kindspec._event (kindspec.py:958) imports life.mind for any live row with events. Green on the base. Not the kind's fault."),
("test_hollow_panel --kind yoke, words, lines","PASS on branch and merge"),
("test_hollow_controls_fuzz --kinds yoke (seed 90817 on both; 11, 222, 3333, 44444 on the merge)","only S4 economy._fail (suite fault); on the branch also F-8 (dials of kinds outside a one-kind run)"),
("test_hollow_minds2, test_hollow_captive_mind --no-world","branch RED 1 each, as reported; PASS on the merge"),
("test_hollow_cantor2 --kind yoke","RED: defy_with (wave order, proved); on the merge also the clean-import check, same cause as the registry's; the 3 s limit also fails on the base"),
("test_hollow_background (not in the builder's report)","RED 9 on the branch. The base has the same 9; the merge has those and 2 more B6 timing checks, run with other load on the machine"),
("test_hollow_ground, test_hollow_economy","RED, the same checks on the base (ground: the same 2; economy: only its 3 s limit)"),
("test_hollow_chores","branch RED 1 as reported; on the base and the merge the suite's Node half does not run (devices.js:3556 of factory-next)"),
("test_hollow_devices","branch PASS; on the base the suite does not start: IndentationError in tests/test_hollow_devices.py at 4d83f02a. The merge is red too"),
("test_hollow_floor2 --kind yoke, seeds 20261223 and 777 (scratch merge with wp28 and wp23)","PASS 8 of 8, twice"),
("test_hollow_castes2 --kind yoke --unit (same tree)","PASS 33 of 33"),
("devkit check_mind --kind yoke","0 failures, 2 notes"),
("Own probes verify/p1, p2, p4-p11","see the findings"),
]
notes=("FAIL: 2 boundary, 5 bugs, 4 minor. The core rule, the economy, the controls guard, creative mode and the floor hold; the faults are at the edges (unconscious women, session end and the eased dial out of the world, untrue readings, junk saves). "
"For the coordinator, not this package: (1) factory-next 4d83f02a has a broken tests/test_hollow_devices.py (IndentationError) and a devices.js that the chores suite's Node half cannot run; (2) kindspec._event must not import life.mind at load, or the first live factory kind turns registry and cantor2 red; (3) the runner's U-E needs a way to state rates per beam, and U6 a ledger entry; (4) the beam moving in a dark hall follows the economy design's row (draw 0 / 0), so it is your decision. "
"Not run: the runner's --world, the balance suite, the real-world suites, G4. Pictures and the client belong to the other verifier. An early probe seemed to show strain lost on return to the world; that was my harness's pins, not the kind.")
V=dict(verdict="FAIL",findings=[dict(kind=k,problem=p,evidence=e,fix=x) for k,p,e,x in F],checked_ok=ok,tests=[dict(name=a,result=b) for a,b in T],notes=notes)
d="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-yoke/"
json.dump(V,open(d+"verdict_server.json","w"),indent=1)
o=["# WP-D2.1 yoke: verdict, server side and mind (head 6bbcdfd9)","","**FAIL**","",notes,"","## Findings"]
for i,(k,p,e,x) in enumerate(F,1): o+=["","### %d. [%s] %s"%(i,k,p),"- Evidence: "+e,"- Fix: "+x]
o+=["","## Checked and right"]+["- "+x for x in ok]+["","## Suites"]+["- **%s**: %s"%t for t in T]
open(d+"verdict_server.md","w").write("\n".join(o)+"\n")
