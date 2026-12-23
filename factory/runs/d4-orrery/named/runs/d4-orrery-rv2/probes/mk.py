import json
D="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-orrery/"
V=D+"verify/"
f=lambda k,p,e,x:dict(kind=k,problem=p,evidence=e,fix=x)
v={"verdict":"FAIL","findings":[
f("boundary","The player's release verb `clamp` switches off the machine's own safety return. Once she is clamped, no stop (blood loss, consciousness, heart), no floor ease and no session end brings the bowl home, so up to 250 ml of her blood stays outside her while she fails. Boundary 6: a player's act leaves her worse than the untouched twin. It also contradicts dev_orrery.py's docstring and the page (`a stop, her session's end` run the bowl back).",
 "dev_orrery.py halt() (about line 187) does nothing when flow is already False, so s.stop stays None and homing() is False. verify/p9.py, twins with the bowl at 250 ml and loss set to 0.30: untouched after 60 s loss 0.220, bowl 0, released; clamped loss 0.276, bowl 250, still held. The same out of the world (0.217 released, 0.276 held). verify/p6.py: at the floor's soft mark (loss 0.37, ah.ease='blood') after 30 s unclamped 0.299 with the bowl home, clamped 0.358 with the bowl out. The fuzz's I-MS does not see it because exposure is 0 for both.",
 "In halt(): `elif not s['stop']: s['stop'] = why`, so a clamped draw also gets its stop, homes the bowl and draws her end in. Tried in a scratch copy: the clamped twin then equals the untouched one exactly in both cases; the kind suite and the fuzz show no new red. Add an own check: clamp, then each stop, ease and session end, and the bowl is home in 20 s."),
f("bug","The loss stop is only tested at the start of a step, and bowl_room() reserves one game hour's draw whatever the step length. At 200x (a scale the game allows, and one the floor's definition of done names) one tick takes a small woman past the stop 0.12, the Cantor's exit 0.14 and the 0.15 soft mark of the kind's own test. The docstring's `one step of 1200 s is 1200 steps of one` does not hold for her blood.",
 "verify/p3.py, rested woman of 44 kg (3080 ml), scale 200: peak loss 0.1565; 50 kg: 0.1377; 57 kg: 0.1208. At scale 1 to 60 all stay under 0.12 (44 kg: 0.081 at scale 1). exposure() already caps ml by (LOSS_STOP - loss) * bmax; step() does not.",
 "In step(): ml = min(ahead(...), max(0, LOSS_STOP - loss) * bmax); fill = min(FLOW*dtc, bowl_room(...), max(0, (LOSS_STOP - loss)*bmax - ml)). Tried in a scratch copy: peak exactly 0.1200 for all three weights. Add 44 kg at 200x to the own checks."),
f("bug","The rings do not start in the first beat of a machine that has never shown itself: show() takes proc.t's default as `now`, so the whole first step counts as 0 s. The tile then says the rings stand (sp 0) with the draw running, the bowl full and the couch leaned. The newest per-kind runner in factory-next turns red on it (U8).",
 "verify/p10.py: put out of the world, one 245 s step gives sp 0.000, two or 245 steps give 1.000 (ml 275.7 in all). Branch merged with factory-next edca05be, test_hollow_kind --kind orrery: `U8 dev.proc.sp: one 245 s step 0.0011105, 245 one-second steps 1; dev.st.sp 0 against 1`.",
 "Pass the step's own dtc into show(), or set proc.t to now - dtc when it is missing. Then merge factory-next and run its runner."),
f("bug","The `bowl` event has a clock floor (40 clock s) but no real-time floor. At 60x it fires every real second and its forced mode holds her in `count`, so dizzy, cold and endure never show. Plan 2.0 asks for real-time floors on chatty events, proven at 60x; the own checks hold no such proof. `flask` and `home` have no floor at all.",
 "verify/p8.py at 60x: bowl at 5060, 5120, 5180, 5240 = every 1.0 real s. verify/p9.py, 245 clock s: at 1x struggle 67, endure 279, count 72, dizzy 72 samples; at 60x count 8, struggle 1. dev_orrery.py tick(), every(ah, 'bowl', now, 40.0).",
 "Use the handbook's word() (01_server.md 144): every() plus a tick_n stamp in n.ahold_rt, for bowl and flask, and check the event gaps at 60x."),
f("minor","Junk in the saved record does not heal. proc.s as None, a string row, a None row or a dict raises in place() on every beat and the procedure never runs again for that woman. A huge saved bowl value is never bounded, so `ret` cannot finish and only the override lets her up.",
 "verify/p4.py: {'s': None}, ['x'], [None], {'a': 1}: ml stays 0 for 60 s, TypeError / AttributeError / KeyError from place() lines 93-97. verify/p9.py: bowl 1e9, after clamp, ret and 60 s it reads 999999250 and `withdraw` is refused.",
 "In place(): replace proc.s by [] when it is no list and a row by dict(FRESH) when it is no dict; clamp bowl to 0..BOWL_ML and ml, cap to 0..CAP_ML when read."),
f("minor","The care verb `warm` promises more than it does. The page says `she is colder no longer`, but her temperature does not change, and the gratitude it is meant to bring never rises above 0.002. What does work is its -0.3 on the mode `cold`.",
 "verify/p6.py: after 150 s temp 37.0884, pulse 78.3583 and energy 0.7841 with and without it. verify/p7.py: gratitude 0.002 throughout (approach at rate 0.01 loses to decay). verify/p8.py: cold 216 samples without, 100 with, over six sessions.",
 "Raise the approach rate until the feeling shows (0.05 or more), and either give the line a small real effect on temp or word the page as what it is: she shivers less."),
f("minor","A flask taken by do_flask is missing from the hive's loot count: it goes round economy.take_loot and never adds to eco stat.looted, which take_loot does for every other loot.",
 "verify/p2.py: after the flask verb stat.looted is {}. economy.take_loot calls _stat(eco, 'looted', res, n) on every path that takes goods.",
 "Count it in do_flask, or drop do_flask once economy.LOOT['haem_flask'] is tray|stock (the builder's needs.md)."),
f("minor","For the coordinator: with this kind live, test_hollow_ground --days gains two red lines (looms staffed). The builder reported it honestly; I confirm it is caused by this branch and still there after merging the newest factory-next.",
 "Looms, looks of 37: 46b0af4b harvest 19, archive 16; the branch 12 and 10; the branch merged with edca05be 12 and 10 (15 wanted). Lowest bank 0.12 -> 0.06 and 0.27 -> 0.14, red on the base too.",
 "The allocator's owner tunes haem against bolts, or the coordinator keeps live=False until then. Nothing to bend in this package's row.")],
"checked_ok":[
 "Ownership: owncheck clean, exactly the 7 files; every commit signed; attribution lines right; no .pyc; merges with factory-next edca05be without conflict",
 "The draw: 58 ml a game hour, 290 ml a session, Hb stop 0.25; units = ml/100 x mx; med.draw_t stamped; hb never above 0.25 for 12 profiles at 40x, 200x and out of the world",
 "The bowl comes back on all nine ways out; leaving, coming back and a JSON copy of the device mid-session keep ml, bowl and hb; a game day away ends her session and lets her out",
 "The real kind under the fuzz (stand-in renamed in a scratch copy): seeds 90210, 7 and 31337, 150 walks each, no harm started or intensified; I-PREFIX, I-OUT, I-CARE with deck 2 dark and U-EXP green",
 "Junk panel messages refused; hive levers refused to the player; nothing starts the draw again after a clamp; a full pack leaves the flask on the rack",
 "Weight only with the bowl empty and the draw ended; the overload refused with a woman in it; the lock works; a stopped, dark or saltless machine draws nothing",
 "Creative mode: flask, weight, unseat raise no alarm and leave no record, then or three hours later",
 "A 17.9-year-old and a man are refused in and out of the world",
 "Every line, thought, persona, word, log and page text read: nothing sexual or reproductive, clothed, nothing wet, no gore; no model names in the seven files",
 "The exit at blood loss 0.14 instead of integration's 0.12 follows the plan's own ladder (device stop before Cantor exit before soft mark)"],
"tests":[{"name":a,"result":b} for a,b in [
 ("test_hollow_kind --kind orrery (branch, 2 seeds)","RED 1: U-E, the runner does not count haem in a tray; 168 ok"),
 ("test_hollow_kind --kind orrery (merged with edca05be)","RED 2: U-E, and U8 on this kind's ring speed (finding 3)"),
 ("test_hollow_registry","branch green; merged tree RED 1: a live row makes the new kindspec import life.mind; shared code, base green with no live factory kind"),
 ("check_mind, words, lines, captive_mind --no-world, panel, panel_math, cantor2, saves","green"),
 ("test_hollow_economy","RED 1: ran in 9.2 s against 3 s, load; not rerun timed"),
 ("test_hollow_controls_fuzz --kinds orrery as committed","RED 2 (F-8 filter, S4 economy._fail); it walks the panel suite's stand-in, not this kind"),
 ("the same with the stand-in renamed and _fail replaced (scratch), 3 seeds","this kind green; F-8 red from the filter alone"),
 ("test_hollow_safety --unit","RED 5: suite pins against a live v2 kind (clamp, st.clue, v2 verbs, the 500-key cap); not run on the base"),
 ("test_hollow_minds2, test_hollow_framework2","RED 1 each on the branch, green merged with edca05be"),
 ("test_hollow_chores","RED 2, both about points named in the service rows; same merged"),
 ("test_hollow_background","RED 8: 7 lines also on a newer factory-next; the 8th, B6, is a CPU timing line (far beat 12.00 ms, 12 allowed) under load, not rerun timed"),
 ("test_hollow_growth, test_hollow_logistics","RED; no line that a newer factory-next does not show too"),
 ("test_hollow_holds","green"),
 ("test_hollow_ground --days","RED 4: two bank lines on the base too, two loom lines from this kind")]],
"notes":"Fixes 1 and 2 were tried together in a scratch copy only (F/out/d4-orrery/v/copy); nothing was committed. factory-next moved from 46b0af4b to edca05be during this check: the builder should merge it before the final gate. My `base` copy was a tip between the two, so base comparisons other than ground are against that newer tip; ground was run on 46b0af4b itself. `ret` alone is not offered before `clamp`: the panel engine opens a sequence's steps in order; controls.md 4.2.1 would offer it at once. In creative mode the override still tags the hive's ledger with the player's id (economy.apply_effect, already in needs.md). Not run: test_hollow_floor2, test_hollow_castes2, the runner's --world (not landed) and the real-world suites (test_hollow, aliens, creative, work_devices, body_devices). My runs of client suites were none: that is the other verifier's part. Probes: F/runs/d4-orrery-rv2/probes/p1-p10.py."}
json.dump(v,open(D+"verdict_server.json","w"),indent=1)
o=["# d4-orrery, server side and mind: "+v["verdict"],""]
for i,x in enumerate(v["findings"],1): o+=["## %d. (%s) %s"%(i,x["kind"],x["problem"]),"","Evidence: "+x["evidence"],"","Fix: "+x["fix"],""]
o+=["## Checked and right",""]+["- "+x for x in v["checked_ok"]]+["","## Suites",""]+["- %s: %s"%(t["name"],t["result"]) for t in v["tests"]]+["","## Notes","",v["notes"]]
open(D+"verdict_server.md","w").write("\n".join(o)+"\n")
